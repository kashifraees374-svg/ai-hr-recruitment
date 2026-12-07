import os
import shutil
import uuid
import zipfile
from typing import List, Optional

from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from app.config import UPLOAD_DIR, ALLOWED_RESUME_EXT, ALLOWED_JD_EXT
from app.services.extractor import extract_text, UnsupportedFileType
from app.schemas.response import ExtractedDocument, UploadResumesResponse, FailedDocument

router = APIRouter(prefix="/upload", tags=["upload"])

# ZIP safety limits — zip bomb / abuse se bachne ke liye
MAX_FILES_IN_ZIP = 200
MAX_ZIP_UNCOMPRESSED_SIZE_MB = 200

# Yeh files/folders zip ke andar hamesha ignore honge (junk/system files)
ZIP_IGNORE_PREFIXES = ("__MACOSX/", ".")
ZIP_IGNORE_NAMES = {".DS_Store", "Thumbs.db"}


def save_upload(file: UploadFile) -> str:
    """
    File ko disk pe unique naam se save karta hai (UUID prefix ke saath),
    taake same session mein bhi do alag files same original naam se
    upload hon toh ek doosre ko overwrite na karein.
    """
    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = UPLOAD_DIR / unique_name
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return str(file_path)


def save_bytes(filename: str, content: bytes) -> str:
    """
    Zip ke andar se nikali gayi file ke raw bytes ko disk pe save karta hai
    (save_upload jaisa hi, lekin UploadFile ki jagah raw bytes ke liye).
    """
    unique_name = f"{uuid.uuid4().hex}_{filename}"
    file_path = UPLOAD_DIR / unique_name
    with open(file_path, "wb") as buffer:
        buffer.write(content)
    return str(file_path)


def is_duplicate_filename(filename: str, already_seen_in_batch: set) -> bool:
    """
    Sirf isi batch (isi request) ke andar duplicate check karta hai —
    disk pe purani uploads ko duplicate nahi mana jayega, kyunke disk
    storage ab sirf temporary scratch space hai (server startup pe clear hoti hai).
    """
    return filename in already_seen_in_batch


def should_ignore_zip_entry(entry_name: str) -> bool:
    """Junk/system files jo zip mein aksar aa jate hain, unko skip karta hai."""
    base_name = os.path.basename(entry_name)

    if not base_name:  # folder entry (trailing slash)
        return True
    if entry_name.startswith(ZIP_IGNORE_PREFIXES):
        return True
    if base_name in ZIP_IGNORE_NAMES:
        return True
    if base_name.startswith("._"):  # macOS resource fork files
        return True

    return False


def process_zip_file(zip_upload: UploadFile, already_seen_in_batch: set) -> tuple[list, list]:
    """
    ZIP file ke andar se sab valid resumes (PDF/DOCX) nikalta hai, extract karta hai,
    aur normal single-file jaisa hi result deta hai: (successful_results, failed_results)
    """
    results = []
    failed = []

    try:
        with zipfile.ZipFile(zip_upload.file) as zf:
            entries = [e for e in zf.infolist() if not should_ignore_zip_entry(e.filename)]

            if len(entries) == 0:
                failed.append(FailedDocument(
                    filename=zip_upload.filename,
                    reason="ZIP file is empty — no usable files found inside."
                ))
                return results, failed

            if len(entries) > MAX_FILES_IN_ZIP:
                failed.append(FailedDocument(
                    filename=zip_upload.filename,
                    reason=f"ZIP contains too many files (max {MAX_FILES_IN_ZIP} allowed)."
                ))
                return results, failed

            total_uncompressed = sum(e.file_size for e in entries)
            if total_uncompressed > MAX_ZIP_UNCOMPRESSED_SIZE_MB * 1024 * 1024:
                failed.append(FailedDocument(
                    filename=zip_upload.filename,
                    reason=f"ZIP contents too large (max {MAX_ZIP_UNCOMPRESSED_SIZE_MB}MB uncompressed)."
                ))
                return results, failed

            for entry in entries:
                # Nested path ho toh sirf actual filename lo (folder structure ignore)
                inner_filename = os.path.basename(entry.filename)
                ext = os.path.splitext(inner_filename)[1].lower()

                if ext == ".zip":
                    failed.append(FailedDocument(
                        filename=inner_filename,
                        reason="Nested ZIP files are not supported."
                    ))
                    continue

                if ext not in ALLOWED_RESUME_EXT:
                    failed.append(FailedDocument(
                        filename=inner_filename,
                        reason=f"Unsupported file type inside ZIP: {ext}"
                    ))
                    continue

                if is_duplicate_filename(inner_filename, already_seen_in_batch):
                    failed.append(FailedDocument(
                        filename=inner_filename,
                        reason="Duplicate filename — this filename appears more than once in this upload batch."
                    ))
                    continue

                already_seen_in_batch.add(inner_filename)

                try:
                    content = zf.read(entry.filename)
                    path = save_bytes(inner_filename, content)
                    extracted_text = extract_text(path)
                    results.append(ExtractedDocument(
                        filename=inner_filename,
                        text=extracted_text,
                        char_count=len(extracted_text)
                    ))
                except (UnsupportedFileType, ValueError) as e:
                    failed.append(FailedDocument(
                        filename=inner_filename,
                        reason=str(e)
                    ))
                except Exception as e:
                    failed.append(FailedDocument(
                        filename=inner_filename,
                        reason=f"Could not read file from ZIP: {e}"
                    ))

    except zipfile.BadZipFile:
        failed.append(FailedDocument(
            filename=zip_upload.filename,
            reason="Corrupted or invalid ZIP file."
        ))

    return results, failed


@router.post("/job-description", response_model=ExtractedDocument)
async def upload_job_description(
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
):
    """Accepts EITHER a file (PDF/DOCX/TXT) OR raw pasted text — not both."""
    has_file = file is not None and file.filename
    has_text = text is not None and text.strip()

    if not has_file and not has_text:
        raise HTTPException(
            status_code=400,
            detail="Provide either a file or text for the job description."
        )

    if has_file and has_text:
        raise HTTPException(
            status_code=400,
            detail="Provide only one input method — file OR text, not both."
        )

    if has_file:
        ext = os.path.splitext(file.filename)[1].lower()

        if ext == ".zip":
            raise HTTPException(
                status_code=400,
                detail="ZIP archives are not supported for job descriptions. Please upload a single PDF, DOCX, or TXT file."
            )

        if ext not in ALLOWED_JD_EXT:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {ext}. Allowed: {', '.join(ALLOWED_JD_EXT)}"
            )

        path = save_upload(file)
        try:
            extracted_text = extract_text(path)
        except (UnsupportedFileType, ValueError) as e:
            raise HTTPException(status_code=422, detail=str(e))

        return ExtractedDocument(
            filename=file.filename,
            text=extracted_text,
            char_count=len(extracted_text)
        )

    cleaned_text = text.strip()
    return ExtractedDocument(
        filename="pasted_text.txt",
        text=cleaned_text,
        char_count=len(cleaned_text)
    )


@router.post("/resumes", response_model=UploadResumesResponse)
async def upload_resumes(files: List[UploadFile] = File(...)):
    """
    Accepts individual PDF/DOCX files AND/OR ZIP archives containing
    multiple PDF/DOCX resumes. Each ZIP is extracted and every valid
    file inside is processed exactly like a normal upload.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided.")

    results = []
    failed = []
    already_seen_in_batch = set()
    total_files_counted = 0

    for file in files:
        ext = os.path.splitext(file.filename)[1].lower()

        # ZIP files — extract and process everything inside
        if ext == ".zip":
            zip_results, zip_failed = process_zip_file(file, already_seen_in_batch)
            results.extend(zip_results)
            failed.extend(zip_failed)
            total_files_counted += len(zip_results) + len(zip_failed)
            continue

        # Unsupported extensions (anything other than PDF/DOCX)
        if ext not in ALLOWED_RESUME_EXT:
            failed.append(FailedDocument(
                filename=file.filename,
                reason=f"Unsupported file type: {ext}"
            ))
            total_files_counted += 1
            continue

        # Duplicate filename — sirf isi batch (isi request) ke andar check hota hai
        if is_duplicate_filename(file.filename, already_seen_in_batch):
            failed.append(FailedDocument(
                filename=file.filename,
                reason="Duplicate filename — this filename appears more than once in this upload batch."
            ))
            total_files_counted += 1
            continue

        already_seen_in_batch.add(file.filename)
        total_files_counted += 1

        try:
            path = save_upload(file)
            extracted_text = extract_text(path)
            results.append(ExtractedDocument(
                filename=file.filename,
                text=extracted_text,
                char_count=len(extracted_text)
            ))
        except (UnsupportedFileType, ValueError) as e:
            failed.append(FailedDocument(
                filename=file.filename,
                reason=str(e)
            ))

    return UploadResumesResponse(
        total_uploaded=total_files_counted,
        results=results,
        failed=failed
    )
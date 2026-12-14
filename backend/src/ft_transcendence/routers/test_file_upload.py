
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile

file_upload = APIRouter(prefix="/fileupload", tags=["fileupload"])

# from typing import Annotated
# import filetype
# UPLOAD_DIR = Path("./uploads")
# UPLOAD_DIR.mkdir(exist_ok=True)
# MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB

# ALLOWED_CONTENT_TYPE =[
#     "image/png",
# ]
# @file_upload.post("")

# def upload_file(file : UploadFile):
#     print(file)
#     print(file.content_type)
#     if hasattr(file.headers, "content_type")  or file.content_type not in ALLOWED_CONTENT_TYPE:
#         return {"you are now allowd"}
#     header = file.file.read(261 * 8)
#     result = filetype.guess(header)
#     if not result or result.mime not in ALLOWED_CONTENT_TYPE:
#         return {"7sltttiii"}
#     print(result.mime)
#     raw_bytes = file.file.read(MAX_UPLOAD_BYTES + 1)
#     if len(raw_bytes) > MAX_UPLOAD_BYTES:
#         raise HTTPException(status_code=413, detail="File too large (max 10 MB).")

#     try:
#         clean_bytes, ext = await asyncio.to_thread(sanitize_image, raw_bytes)
#     except ValueError as e:
#         raise HTTPException(status_code=400, detail=str(e))
#     return {"filename" : file.filename }


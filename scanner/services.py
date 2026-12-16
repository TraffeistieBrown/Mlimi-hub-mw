from django.conf import settings
import os
import json
import re
import google.generativeai as genai
from PIL import Image
import logging

logger = logging.getLogger(__name__)

UNABLE = {'status': 'unable_to_determine', 'label': 'Unable to determine', 'confidence': 0.0,
          'model_version': 'none', 'advice': '', 'guidance': '', 'recommendation': ''}


def _unable(label, advice=''):
    result = dict(UNABLE)
    result['label'] = label
    result['advice'] = result['guidance'] = result['recommendation'] = advice
    return result


def _extract_document_text(file_path, extension):
    """Best-effort text extraction for uploaded documents (no OCR)."""
    if extension == '.txt':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as handle:
            return handle.read()
    if extension == '.docx':
        from docx import Document
        document = Document(file_path)
        parts = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
        for table in document.tables:
            for row in table.rows:
                parts.extend(cell.text for cell in row.cells if cell.text.strip())
        return '\n'.join(parts)
    return ''


def analyse_upload(file_path, category, subject_name):
    """Screen a photo, or a PDF/DOCX/TXT document describing the problem.

    Photos keep the previous vision flow. PDFs are sent to Gemini as a
    native PDF part; DOCX/TXT files have their text extracted and sent
    with the prompt. Anything unusable returns 'unable_to_determine'
    rather than guessing.
    """
    api_key = getattr(settings, 'GEMINI_API_KEY', '') or os.getenv('GEMINI_API_KEY', '')
    if not api_key:
        logger.error("GEMINI_API_KEY not configured")
        return _unable('AI model not configured - missing GEMINI_API_KEY')

    extension = os.path.splitext(file_path)[1].lower()
    is_image = extension in ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp')
    document_text = ''
    pdf_data = None
    if is_image:
        pass
    elif extension == '.pdf':
        with open(file_path, 'rb') as handle:
            pdf_data = handle.read()
    elif extension in ('.docx', '.txt'):
        try:
            document_text = _extract_document_text(file_path, extension)[:12000]
        except Exception as e:
            logger.exception("Document text extraction failed")
            document_text = ''
        if not document_text.strip():
            return _unable('Unable to determine - no readable text was found in that document')
    else:
        return _unable('Unable to determine - unsupported file type')

    genai.configure(api_key=api_key)
    # Use current valid Gemini model names
    models_to_try = [
        "gemini-1.5-flash",
        "gemini-1.5-flash-8b",
        "gemini-1.5-pro",
    ]
    last_error = ""

    for model_name in models_to_try:
        try:
            model = genai.GenerativeModel(
                model_name,
                generation_config={"response_mime_type": "application/json"}
            )
            prompt = f"""You are an expert crop and livestock doctor in Malawi.
            Category: {category}, Subject: {subject_name}.
            """
            if is_image:
                prompt += "Look at this photo. Identify the disease, pest, or problem.\n"
                content = [prompt, Image.open(file_path)]
            elif pdf_data is not None:
                prompt += "Read this PDF document about the crop or animal problem. Identify the disease, pest, or problem described.\n"
                content = [prompt, {"mime_type": "application/pdf", "data": pdf_data}]
            else:
                prompt += f"The farmer supplied this written description:\n<<< {document_text} >>>\nIdentify the disease, pest, or problem described.\n"
                content = [prompt]
            prompt += """You MUST reply ONLY as JSON, no other text:
            {"label": "Disease name or Healthy or Unable to determine", "confidence": 0.85, "advice": "Simple treatment in English and Chichewa, 2-3 sentences"}
            If the crop looks healthy, label is "Healthy" with confidence 0.8.
            Only use "Unable to determine" if the photo or document is completely unclear.
            Do not give medicine or pesticide dosages.
            """
            response = model.generate_content(content)
            text = response.text or ""
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                data = json.loads(match.group(0))
                advice_text = data.get('advice', '')
                conf = float(data.get('confidence', 0))
                label = data.get('label', 'Unable to determine')
                status = 'healthy' if label.strip().lower() == 'healthy' else ('complete' if conf > 0 else 'unable_to_determine')
                return {
                    'status': status,
                    'label': label,
                    'confidence': conf,
                    'model_version': model_name,
                    'advice': advice_text,
                    'guidance': advice_text,
                    'recommendation': advice_text,
                }
            return {'status': 'complete', 'label': 'See guidance below', 'confidence': 0.65, 'model_version': model_name, 'advice': text, 'guidance': text, 'recommendation': text}
        except Exception as e:
            last_error = str(e)[:200]
            logger.warning(f"Model {model_name} failed: {last_error}, trying next...")
            continue

    logger.error(f"All Gemini models failed: {last_error}")
    return _unable(f'Gemini error: {last_error}', f'Gemini error: {last_error}')


def analyse_image(image_path, category, subject_name):
    return analyse_upload(image_path, category, subject_name)

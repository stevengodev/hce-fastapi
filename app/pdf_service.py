from weasyprint import HTML
from fastapi.templating import Jinja2Templates


templates = Jinja2Templates(directory="app/templates")

async def generar_pdf(template_name: str, context: dict, output_path: str):
    html = templates.get_template(template_name).render(context)
    HTML(string=html).write_pdf(output_path)
    return output_path
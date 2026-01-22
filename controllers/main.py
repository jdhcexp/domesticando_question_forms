import base64

from odoo import http
from odoo.http import request


class QuestionnairePortal(http.Controller):
    @http.route(
        ["/questionnaire/<int:response_id>/<string:access_token>"],
        type="http",
        auth="public",
        website=True,
    )
    def portal_questionnaire(self, response_id, access_token, **post):
        response = request.env["domesticando.question.response"].sudo().browse(response_id)
        if not response or response.access_token != access_token:
            return request.not_found()
        if request.httprequest.method == "POST":
            for line in response.line_ids:
                if line.question_type == "open":
                    line.answer_text = post.get(f"answer_{line.id}", "")
                    line.option_ids = [(5, 0, 0)]
                    line.answer_file = False
                    line.answer_file_name = False
                elif line.question_type == "file":
                    upload = request.httprequest.files.get(f"file_{line.id}")
                    if upload:
                        line.answer_file = base64.b64encode(upload.read())
                        line.answer_file_name = upload.filename
                else:
                    option_ids = request.httprequest.form.getlist(f"option_{line.id}")
                    option_ids = [int(x) for x in option_ids if x]
                    line.option_ids = [(6, 0, option_ids)]
                    line.answer_text = False
                    line.answer_file = False
                    line.answer_file_name = False
            if post.get("submit"):
                response.action_submit()
            return request.redirect(
                f"/questionnaire/{response_id}/{access_token}"
            )
        return request.render(
            "domesticando_question_forms.portal_questionnaire_form",
            {"response": response},
        )

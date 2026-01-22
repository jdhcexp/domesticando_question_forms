from odoo import _, api, fields, models
from odoo.exceptions import UserError


class HrApplicant(models.Model):
    _inherit = "hr.applicant"

    photo = fields.Image(string="Photo")
    questionnaire_response_ids = fields.One2many(
        "domesticando.question.response",
        "applicant_id",
        string="Questionnaire Responses",
    )

    def action_create_questionnaire_response(self):
        self.ensure_one()
        forms = self.job_id.question_form_ids
        if not forms:
            raise UserError(
                _("No questionnaire is configured for this job position.")
            )
        responses = self.env["domesticando.question.response"]
        for form in forms:
            response = responses.search(
                [("applicant_id", "=", self.id), ("form_id", "=", form.id)],
                limit=1,
            )
            if not response:
                response = responses.create(
                    {
                        "applicant_id": self.id,
                        "form_id": form.id,
                    }
                )
                response._prepare_lines()
            responses |= response
        action = {
            "type": "ir.actions.act_window",
            "name": _("Questionnaire Responses"),
            "res_model": "domesticando.question.response",
            "view_mode": "list,form",
            "domain": [("id", "in", responses.ids)],
        }
        if len(responses) == 1:
            action["res_id"] = responses.id
            action["view_mode"] = "form"
        return action

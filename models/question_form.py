from odoo import api, fields, models
from odoo.exceptions import ValidationError


class QuestionForm(models.Model):
    _name = "domesticando.question.form"
    _description = "Question Form"

    name = fields.Char(required=True)
    description = fields.Text()
    job_id = fields.Many2one(
        "hr.job",
        string="Job Position",
        ondelete="set null",
    )
    question_ids = fields.One2many(
        "domesticando.question",
        "form_id",
        string="Questions",
        copy=True,
    )

    def _ensure_responses_for_job_applicants(self):
        Response = self.env["domesticando.question.response"]
        for form in self:
            if not form.job_id:
                continue
            applicants = self.env["hr.applicant"].search([("job_id", "=", form.job_id.id)])
            if not applicants:
                continue
            existing = Response.search(
                [
                    ("form_id", "=", form.id),
                    ("applicant_id", "in", applicants.ids),
                ]
            )
            existing_applicant_ids = set(existing.mapped("applicant_id").ids)
            missing_applicants = applicants.filtered(
                lambda applicant: applicant.id not in existing_applicant_ids
            )
            if not missing_applicants:
                continue
            Response.create(
                [
                    {"form_id": form.id, "applicant_id": applicant.id}
                    for applicant in missing_applicants
                ]
            )

    @api.model_create_multi
    def create(self, vals_list):
        forms = super().create(vals_list)
        forms._ensure_responses_for_job_applicants()
        return forms

    def write(self, vals):
        result = super().write(vals)
        if "job_id" in vals:
            self._ensure_responses_for_job_applicants()
        return result


class Question(models.Model):
    _name = "domesticando.question"
    _description = "Question"
    _order = "sequence, id"

    name = fields.Char(string="Question", required=True)
    sequence = fields.Integer(default=10)
    form_id = fields.Many2one(
        "domesticando.question.form",
        required=True,
        ondelete="cascade",
    )
    question_type = fields.Selection(
        [
            ("open", "Open"),
            ("multiple", "Multiple choice"),
            ("file", "File"),
        ],
        default="open",
        required=True,
    )
    option_ids = fields.One2many(
        "domesticando.question.option",
        "question_id",
        string="Options",
        copy=True,
    )
    options_summary = fields.Char(
        string="Options Summary",
        compute="_compute_options_summary",
    )

    @api.depends("question_type", "option_ids.name")
    def _compute_options_summary(self):
        for question in self:
            if question.question_type != "multiple":
                question.options_summary = ""
                continue
            option_names = question.option_ids.mapped("name")
            question.options_summary = ", ".join(option_names)

    @api.constrains("question_type", "option_ids")
    def _check_multiple_choice_options(self):
        for question in self:
            if question.question_type == "multiple" and not question.option_ids:
                raise ValidationError(
                    "Multiple choice questions must have at least one option."
                )


class QuestionOption(models.Model):
    _name = "domesticando.question.option"
    _description = "Question Option"
    _order = "sequence, id"

    name = fields.Char(string="Option", required=True)
    sequence = fields.Integer(default=10)
    question_id = fields.Many2one(
        "domesticando.question",
        required=True,
        ondelete="cascade",
    )

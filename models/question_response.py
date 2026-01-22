import uuid

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class QuestionResponse(models.Model):
    _name = "domesticando.question.response"
    _description = "Questionnaire Response"
    _inherit = ["portal.mixin"]
    _order = "id desc"

    applicant_id = fields.Many2one(
        "hr.applicant",
        required=True,
        ondelete="cascade",
    )
    form_id = fields.Many2one(
        "domesticando.question.form",
        required=True,
        ondelete="cascade",
    )
    job_id = fields.Many2one(
        related="applicant_id.job_id",
        store=True,
        readonly=True,
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("submitted", "Submitted"),
        ],
        default="draft",
        required=True,
    )
    line_ids = fields.One2many(
        "domesticando.question.response.line",
        "response_id",
        string="Answers",
        copy=True,
    )
    display_name = fields.Char(compute="_compute_display_name", store=True)
    portal_url = fields.Char(
        string="Portal URL",
        compute="_compute_portal_url",
    )

    _sql_constraints = [
        (
            "unique_applicant_form",
            "unique(applicant_id, form_id)",
            "There is already a response for this applicant and form.",
        )
    ]

    @api.depends("applicant_id", "form_id")
    def _compute_display_name(self):
        for response in self:
            applicant = response.applicant_id.partner_name or response.applicant_id.name
            form = response.form_id.name
            response.display_name = f"{form} - {applicant}" if form else applicant

    def _compute_portal_url(self):
        for response in self:
            if response.applicant_id:
                response.portal_url = (
                    f"/questionnaire/{response.id}/{response.access_token or ''}"
                )
            else:
                response.portal_url = False

    @api.model_create_multi
    def create(self, vals_list):
        responses = super().create(vals_list)
        responses._ensure_access_token()
        responses._prepare_lines()
        return responses

    def _prepare_lines(self):
        for response in self:
            if response.line_ids:
                continue
            values = []
            for question in response.form_id.question_ids:
                values.append(
                    (
                        0,
                        0,
                        {
                            "question_id": question.id,
                        },
                    )
                )
            response.line_ids = values

    def action_submit(self):
        for response in self:
            missing = response.line_ids.filtered(lambda l: l._is_missing_answer())
            if missing:
                raise ValidationError(
                    _("Please answer all required questions before submitting.")
                )
            response.state = "submitted"

    def _ensure_access_token(self):
        for response in self:
            if not response.access_token:
                response.access_token = uuid.uuid4().hex

    def action_open_portal_link(self):
        self.ensure_one()
        if not self.applicant_id:
            return False
        self._ensure_access_token()
        return {
            "type": "ir.actions.act_url",
            "url": self.portal_url,
            "target": "new",
        }

    def action_open_questionnaire(self):
        self.ensure_one()
        self._prepare_lines()
        return {
            "type": "ir.actions.act_window",
            "name": _("Questionnaire Response"),
            "res_model": "domesticando.question.response",
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }


class QuestionResponseLine(models.Model):
    _name = "domesticando.question.response.line"
    _description = "Questionnaire Response Line"
    _order = "sequence, id"

    response_id = fields.Many2one(
        "domesticando.question.response",
        required=True,
        ondelete="cascade",
    )
    question_id = fields.Many2one(
        "domesticando.question",
        required=True,
        ondelete="cascade",
    )
    question_type = fields.Selection(
        related="question_id.question_type",
        store=True,
        readonly=True,
    )
    sequence = fields.Integer(related="question_id.sequence", store=True, readonly=True)
    answer_text = fields.Text(string="Answer")
    answer_file = fields.Binary(string="File")
    answer_file_name = fields.Char(string="Filename")
    option_ids = fields.Many2many(
        "domesticando.question.option",
        "domesticando_question_response_option_rel",
        "line_id",
        "option_id",
        string="Selected Options",
        domain="[('question_id', '=', question_id)]",
    )

    def _is_missing_answer(self):
        self.ensure_one()
        if self.question_type == "open":
            return not (self.answer_text or "").strip()
        if self.question_type == "file":
            return not self.answer_file
        return not self.option_ids

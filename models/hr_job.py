from odoo import fields, models


class HrJob(models.Model):
    _inherit = "hr.job"

    question_form_ids = fields.One2many(
        "domesticando.question.form",
        "job_id",
        string="Question Forms",
    )

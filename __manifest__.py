{
    "name": "Domesticando Question Forms",
    "summary": "Create questionnaires with open and multiple-choice questions",
    "version": "19.0.1.0.0",
    "category": "Tools",
    "license": "LGPL-3",
    "author": "Juan Horta",
    "depends": ["base", "hr_recruitment", "portal", "website"],
    "data": [
        "security/ir.model.access.csv",
        "views/question_form_views.xml",
        "views/question_response_views.xml",
        "views/hr_applicant_views.xml",
        "views/menu.xml",
        "views/portal_questionnaire_templates.xml",
    ],
    "installable": True,
    "application": True,
}

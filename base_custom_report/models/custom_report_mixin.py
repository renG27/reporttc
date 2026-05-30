import base64
from odoo import models, api, _
from odoo.exceptions import UserError

class CustomReportMixin(models.AbstractModel):
    _name = 'custom.report.mixin'
    _description = 'Custom Report Mixin & Preview Engine'

    @api.model
    def _get_preview_report_xml_id(self):
        """ 
        OVERRIDE method ini di model spesifik (misal: purchase.order).
        Return: String XML ID dari report action (contoh: 'purchase.action_report_purchase_order')
        """
        raise NotImplementedError(_("Definisikan _get_preview_report_xml_id() di model turunan! (e.g., return 'module.report_id')"))

    def action_preview_report(self):
        self.ensure_one()
        report_xml_id = self._get_preview_report_xml_id()
        report_action = self.env['ir.actions.report']._get_report_from_name(report_xml_id)
        
        if not report_action:
            raise UserError(_("Report XML ID %s tidak ditemukan.", report_xml_id))

        # Render PDF di background
        pdf_content, _ = report_action._render_qweb_pdf(self.ids)
        pdf_base64 = base64.b64encode(pdf_content)

        # Buat Transient record untuk wizard
        wizard = self.env['report.preview.wizard'].create({
            'name': f"Preview - {self.display_name or 'Document'}",
            'pdf_file': pdf_base64,
        })

        return {
            'name': _('Report Preview'),
            'type': 'ir.actions.act_window',
            'res_model': 'report.preview.wizard',
            'res_id': wizard.id,
            'view_mode': 'form',
            'target': 'new',
        }
# © 2026 Solvos Consultoría Informática (<http://www.solvos.es>)
# License LGPL-3 - See https://www.gnu.org/licenses/lgpl-3.0.html

from odoo import api, fields, models, Command, _


class LogisticsScheduleUnlinkAccountMove(models.TransientModel):
    _name = 'logistics.schedule.unlink.account.move.wizard'
    _description = "Logistics Schedule Unlink from Invoice wizard"

    logistics_schedule_ids = fields.Many2many(
        'logistics.schedule',
        'logistics_schedule_unlink_account_move_wizard_rel',
        readonly=True,
    )
    account_move_ids = fields.Many2many(
        'account.move',
        compute='_compute_account_move_ids',
        string="Affected invoices",
    )

    @api.depends('logistics_schedule_ids')
    def _compute_account_move_ids(self):
        for wiz in self:
            wiz.account_move_ids = wiz.logistics_schedule_ids.mapped('account_move_id')

    def unlink_invoice(self):
        for ls in self.logistics_schedule_ids:
            line = ls.account_move_line_id
            line.agg_logistics_schedule_ids = [Command.unlink(ls.id)]
            if line.logistics_schedule_id == ls:
                line.logistics_schedule_id = False
        self.logistics_schedule_ids.write({
            'account_move_line_id': False,
            'state': 'ready'
        })
        if len(self.logistics_schedule_ids) == 1:
            return self.logistics_schedule_ids.action_logistics_schedule_form_view()

from odoo import models, fields, api
from datetime import timedelta

class HotelRoomType(models.Model):
    _name = 'hotel.room.type'
    _description = 'Loại phòng'

    name = fields.Char(string='Tên loại', required=True)
    code = fields.Char(string='Mã loại')


class HotelService(models.Model):
    _name = 'hotel.service'
    _description = 'Dịch vụ đi kèm'

    name = fields.Char(string='Tên dịch vụ', required=True)
    price = fields.Integer(string='Giá dịch vụ')


class HotelCustomer(models.Model):
    _name = 'hotel.customer'
    _description = 'Khách hàng'

    name = fields.Char(string='Tên khách', required=True)
    identity_card = fields.Char(string='Số CMND/CCCD')
    phone = fields.Char(string='Số điện thoại')


class HotelRoom(models.Model):
    _name = 'hotel.room'
    _description = 'Phòng khách sạn'

    name = fields.Char(string='Số phòng', required=True)
    floor = fields.Integer(string='Tầng')
    price_per_night = fields.Integer(string='Giá thuê 1 đêm')
    status = fields.Selection([
        ('available', 'Trống'),
        ('occupied', 'Đang ở'),
        ('maintenance', 'Bảo trì')
    ], default='available', string='Trạng thái')

    type_id = fields.Many2one('hotel.room.type', string='Loại phòng')


class HotelBooking(models.Model):
    _name = 'hotel.booking'
    _description = 'Phiếu Đặt phòng'

    code = fields.Char(string='Mã booking')
    check_in = fields.Date(string='Ngày nhận phòng', default=fields.Date.context_today)
    check_out = fields.Date(string='Ngày trả phòng')

    duration = fields.Integer(
        string='Số đêm lưu trú',
        compute='_compute_duration',
        store=True
    )

    total_amount = fields.Integer(
        string='Tổng thành tiền',
        compute='_compute_total_amount',
        store=True
    )

    state = fields.Selection([
        ('draft', 'Nháp'),
        ('confirmed', 'Đã xác nhận'),
        ('done', 'Hoàn thành')
    ], default='draft', string='Trạng thái')

    customer_id = fields.Many2one('hotel.customer', string='Khách hàng')
    room_id = fields.Many2one('hotel.room', string='Phòng')
    service_ids = fields.Many2many('hotel.service', string='Dịch vụ đi kèm')

    @api.depends('check_in', 'check_out')
    def _compute_duration(self):
        for record in self:
            if record.check_in and record.check_out:
                record.duration = max(
                    (record.check_out - record.check_in).days, 0
                )
            else:
                record.duration = 0

    @api.depends('room_id.price_per_night', 'duration', 'service_ids.price')
    def _compute_total_amount(self):
        for record in self:
            room_price = (record.room_id.price_per_night or 0) * record.duration
            service_price = sum(record.service_ids.mapped('price'))
            record.total_amount = room_price + service_price

    @api.onchange('room_id')
    def _onchange_room_id(self):
        if self.room_id and self.room_id.status == 'maintenance':
            return {
                'warning': {
                    'title': 'Cảnh báo',
                    'message': 'Phòng này đang bảo trì, vui lòng chọn phòng khác!'
                }
            }

    @api.onchange('check_in')
    def _onchange_check_in(self):
        if self.check_in:
            self.check_out = self.check_in + timedelta(days=1)

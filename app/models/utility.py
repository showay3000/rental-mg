from datetime import datetime
from app import db

class Utility(db.Model):
    __tablename__ = 'utilities'
    
    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    utility_type = db.Column(db.String(50), nullable=False)  # electricity, water, gas, wifi, etc.
    provider_name = db.Column(db.String(100))
    account_number = db.Column(db.String(100))
    rate_per_unit = db.Column(db.Numeric(10, 4))  # Rate per kWh, gallon, etc.
    billing_cycle = db.Column(db.String(20), default='monthly')  # monthly, bi-monthly, etc.
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    usage_records = db.relationship('UtilityUsage', backref='utility', lazy='dynamic')
    bills = db.relationship('UtilityBill', backref='utility', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'property_id': self.property_id,
            'utility_type': self.utility_type,
            'provider_name': self.provider_name,
            'account_number': self.account_number,
            'rate_per_unit': float(self.rate_per_unit) if self.rate_per_unit else None,
            'billing_cycle': self.billing_cycle,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<Utility {self.utility_type} - {self.provider_name}>'

class UtilityUsage(db.Model):
    __tablename__ = 'utility_usages'
    
    id = db.Column(db.Integer, primary_key=True)
    utility_id = db.Column(db.Integer, db.ForeignKey('utilities.id'), nullable=False)
    unit_id = db.Column(db.Integer, db.ForeignKey('units.id'), nullable=False)
    reading_date = db.Column(db.Date, nullable=False)
    current_reading = db.Column(db.Numeric(10, 2), nullable=False)
    previous_reading = db.Column(db.Numeric(10, 2))
    usage_amount = db.Column(db.Numeric(10, 2))  # Calculated usage
    cost = db.Column(db.Numeric(10, 2))  # Calculated cost
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'utility_id': self.utility_id,
            'unit_id': self.unit_id,
            'reading_date': self.reading_date.isoformat() if self.reading_date else None,
            'current_reading': float(self.current_reading) if self.current_reading else None,
            'previous_reading': float(self.previous_reading) if self.previous_reading else None,
            'usage_amount': float(self.usage_amount) if self.usage_amount else None,
            'cost': float(self.cost) if self.cost else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<UtilityUsage {self.id} - {self.reading_date}>'

class UtilityBill(db.Model):
    __tablename__ = 'utility_bills'
    
    id = db.Column(db.Integer, primary_key=True)
    utility_id = db.Column(db.Integer, db.ForeignKey('utilities.id'), nullable=False)
    unit_id = db.Column(db.Integer, db.ForeignKey('units.id'), nullable=False)
    billing_period_start = db.Column(db.Date, nullable=False)
    billing_period_end = db.Column(db.Date, nullable=False)
    total_usage = db.Column(db.Numeric(10, 2), nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='unpaid')  # unpaid, paid, overdue
    paid_date = db.Column(db.Date)
    payment_id = db.Column(db.Integer, db.ForeignKey('payments.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    payment = db.relationship('Payment', backref='utility_bill')
    
    def to_dict(self):
        return {
            'id': self.id,
            'utility_id': self.utility_id,
            'unit_id': self.unit_id,
            'billing_period_start': self.billing_period_start.isoformat() if self.billing_period_start else None,
            'billing_period_end': self.billing_period_end.isoformat() if self.billing_period_end else None,
            'total_usage': float(self.total_usage) if self.total_usage else None,
            'total_amount': float(self.total_amount) if self.total_amount else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'status': self.status,
            'paid_date': self.paid_date.isoformat() if self.paid_date else None,
            'payment_id': self.payment_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<UtilityBill {self.id} - {self.total_amount}>' 
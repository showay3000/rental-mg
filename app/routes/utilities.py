from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.utility import Utility, UtilityUsage, UtilityBill
from app.models.property import Unit
from app.models.property import Property
from app.utils.decorators import validate_json, handle_errors, tenant_required, landlord_required
from app.utils.validators import validate_amount, validate_date
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

utilities_bp = Blueprint('utilities', __name__)

@utilities_bp.route('/', methods=['GET'])
@jwt_required()
@tenant_required
def get_utilities():
    """Get utilities for current user's units"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get user's units
        units = Unit.query.filter_by(tenant_id=current_user_id).all()
        unit_ids = [unit.id for unit in units]
        
        # Get utilities for these units' properties
        utilities = []
        for unit in units:
            property_utilities = Utility.query.filter_by(property_id=unit.property_id, is_active=True).all()
            for utility in property_utilities:
                utilities.append(utility.to_dict())
        
        return jsonify({
            'utilities': utilities
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@utilities_bp.route('/usage', methods=['GET'])
@jwt_required()
@tenant_required
def get_usage():
    """Get utility usage for current user"""
    try:
        current_user_id = get_jwt_identity()
        unit_id = request.args.get('unit_id', type=int)
        utility_id = request.args.get('utility_id', type=int)
        
        # Get user's units
        units = Unit.query.filter_by(tenant_id=current_user_id).all()
        unit_ids = [unit.id for unit in units]
        
        # Filter by unit if specified
        if unit_id and unit_id not in unit_ids:
            return jsonify({'error': 'Unit not found or access denied'}), 404
        
        query = UtilityUsage.query
        if unit_id:
            query = query.filter_by(unit_id=unit_id)
        else:
            query = query.filter(UtilityUsage.unit_id.in_(unit_ids))
        
        if utility_id:
            query = query.filter_by(utility_id=utility_id)
        
        usage_records = query.order_by(UtilityUsage.reading_date.desc()).all()
        
        return jsonify({
            'usage_records': [record.to_dict() for record in usage_records]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@utilities_bp.route('/usage', methods=['POST'])
@jwt_required()
@tenant_required
@validate_json
@handle_errors
def submit_usage():
    """Submit utility usage reading"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['utility_id', 'unit_id', 'current_reading', 'reading_date']
        missing_fields = []
        for field in required_fields:
            if not data.get(field):
                missing_fields.append(field)
        
        if missing_fields:
            return jsonify({'error': f'Missing required fields: {", ".join(missing_fields)}'}), 400
        
        # Validate reading
        if not validate_amount(data['current_reading']):
            return jsonify({'error': 'Invalid reading value'}), 400
        
        # Validate date
        if not validate_date(data['reading_date']):
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        # Check if unit exists and user has access
        unit = Unit.query.get(data['unit_id'])
        if not unit or unit.tenant_id != current_user_id:
            return jsonify({'error': 'Unit not found or access denied'}), 404
        
        # Check if utility exists
        utility = Utility.query.get(data['utility_id'])
        if not utility:
            return jsonify({'error': 'Utility not found'}), 404
        
        # Get previous reading
        previous_usage = UtilityUsage.query.filter_by(
            utility_id=data['utility_id'],
            unit_id=data['unit_id']
        ).order_by(UtilityUsage.reading_date.desc()).first()
        
        previous_reading = previous_usage.current_reading if previous_usage else 0
        
        # Calculate usage and cost
        usage_amount = float(data['current_reading']) - float(previous_reading)
        cost = usage_amount * float(utility.rate_per_unit) if utility.rate_per_unit else 0
        
        # Create usage record
        usage_record = UtilityUsage(
            utility_id=data['utility_id'],
            unit_id=data['unit_id'],
            reading_date=datetime.strptime(data['reading_date'], '%Y-%m-%d').date(),
            current_reading=data['current_reading'],
            previous_reading=previous_reading,
            usage_amount=usage_amount,
            cost=cost
        )
        
        db.session.add(usage_record)
        db.session.commit()
        
        return jsonify({
            'message': 'Usage submitted successfully',
            'usage_record': usage_record.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@utilities_bp.route('/bills', methods=['GET'])
@jwt_required()
@tenant_required
def get_bills():
    """Get utility bills for current user"""
    try:
        current_user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Get user's units
        units = Unit.query.filter_by(tenant_id=current_user_id).all()
        unit_ids = [unit.id for unit in units]
        
        bills = UtilityBill.query.filter(UtilityBill.unit_id.in_(unit_ids))\
            .order_by(UtilityBill.billing_period_end.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'bills': [bill.to_dict() for bill in bills.items],
            'total': bills.total,
            'pages': bills.pages,
            'current_page': bills.page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@utilities_bp.route('/bills/<int:bill_id>', methods=['GET'])
@jwt_required()
@tenant_required
def get_bill(bill_id):
    """Get specific utility bill"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get user's units
        units = Unit.query.filter_by(tenant_id=current_user_id).all()
        unit_ids = [unit.id for unit in units]
        
        bill = UtilityBill.query.filter_by(id=bill_id).first()
        if not bill or bill.unit_id not in unit_ids:
            return jsonify({'error': 'Bill not found'}), 404
        
        return jsonify({
            'bill': bill.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@utilities_bp.route('/generate-bill', methods=['POST'])
@jwt_required()
@landlord_required
@validate_json
@handle_errors
def generate_bill():
    """Generate utility bill (landlord/admin only)"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['utility_id', 'unit_id', 'billing_period_start', 'billing_period_end']
        missing_fields = []
        for field in required_fields:
            if not data.get(field):
                missing_fields.append(field)
        
        if missing_fields:
            return jsonify({'error': f'Missing required fields: {", ".join(missing_fields)}'}), 400
        
        # Validate dates
        if not validate_date(data['billing_period_start']) or not validate_date(data['billing_period_end']):
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        # Check if utility and unit exist
        utility = Utility.query.get(data['utility_id'])
        unit = Unit.query.get(data['unit_id'])
        
        if not utility or not unit:
            return jsonify({'error': 'Utility or unit not found'}), 404
        
        # Calculate total usage for the period
        start_date = datetime.strptime(data['billing_period_start'], '%Y-%m-%d').date()
        end_date = datetime.strptime(data['billing_period_end'], '%Y-%m-%d').date()
        
        usage_records = UtilityUsage.query.filter(
            UtilityUsage.utility_id == data['utility_id'],
            UtilityUsage.unit_id == data['unit_id'],
            UtilityUsage.reading_date >= start_date,
            UtilityUsage.reading_date <= end_date
        ).all()
        
        total_usage = sum(float(record.usage_amount) for record in usage_records)
        total_amount = total_usage * float(utility.rate_per_unit) if utility.rate_per_unit else 0
        
        # Calculate due date (30 days from end of billing period)
        due_date = end_date + relativedelta(days=30)
        
        # Create bill
        bill = UtilityBill(
            utility_id=data['utility_id'],
            unit_id=data['unit_id'],
            billing_period_start=start_date,
            billing_period_end=end_date,
            total_usage=total_usage,
            total_amount=total_amount,
            due_date=due_date
        )
        
        db.session.add(bill)
        db.session.commit()
        
        return jsonify({
            'message': 'Bill generated successfully',
            'bill': bill.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@utilities_bp.route('/analytics', methods=['GET'])
@jwt_required()
@tenant_required
def get_analytics():
    """Get utility usage analytics for current user"""
    try:
        current_user_id = get_jwt_identity()
        unit_id = request.args.get('unit_id', type=int)
        months = request.args.get('months', 6, type=int)
        
        # Get user's units
        units = Unit.query.filter_by(tenant_id=current_user_id).all()
        unit_ids = [unit.id for unit in units]
        
        if unit_id and unit_id not in unit_ids:
            return jsonify({'error': 'Unit not found or access denied'}), 404
        
        # Calculate date range
        end_date = date.today()
        start_date = end_date - relativedelta(months=months)
        
        # Get usage data
        query = UtilityUsage.query.filter(
            UtilityUsage.reading_date >= start_date,
            UtilityUsage.reading_date <= end_date
        )
        
        if unit_id:
            query = query.filter_by(unit_id=unit_id)
        else:
            query = query.filter(UtilityUsage.unit_id.in_(unit_ids))
        
        usage_records = query.all()
        
        # Group by utility type and month
        analytics = {}
        for record in usage_records:
            utility = Utility.query.get(record.utility_id)
            if not utility:
                continue
            
            utility_type = utility.utility_type
            month_key = record.reading_date.strftime('%Y-%m')
            
            if utility_type not in analytics:
                analytics[utility_type] = {}
            
            if month_key not in analytics[utility_type]:
                analytics[utility_type][month_key] = {
                    'usage': 0,
                    'cost': 0
                }
            
            analytics[utility_type][month_key]['usage'] += float(record.usage_amount or 0)
            analytics[utility_type][month_key]['cost'] += float(record.cost or 0)
        
        return jsonify({
            'analytics': analytics,
            'period': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat()
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500 
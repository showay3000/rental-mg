from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.payment import Payment, ScheduledPayment
from app.models.user import User
from app.models.property import Unit
from app.utils.decorators import validate_json, handle_errors, tenant_required
from app.utils.validators import validate_amount, validate_date
from datetime import datetime, date
import stripe
from config import Config

payments_bp = Blueprint('payments', __name__)

# Initialize Stripe
stripe.api_key = Config.STRIPE_SECRET_KEY

@payments_bp.route('/', methods=['GET'])
@jwt_required()
@tenant_required
def get_payments():
    """Get payment history for current user"""
    try:
        current_user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        payments = Payment.query.filter_by(user_id=current_user_id)\
            .order_by(Payment.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'payments': [payment.to_dict() for payment in payments.items],
            'total': payments.total,
            'pages': payments.pages,
            'current_page': payments.page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/', methods=['POST'])
@jwt_required()
@tenant_required
@validate_json
@handle_errors
def create_payment():
    """Create a new payment"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['amount', 'payment_type', 'payment_method', 'unit_id', 'due_date']
        missing_fields = []
        for field in required_fields:
            if not data.get(field):
                missing_fields.append(field)
        
        if missing_fields:
            return jsonify({'error': f'Missing required fields: {", ".join(missing_fields)}'}), 400
        
        # Validate amount
        if not validate_amount(data['amount']):
            return jsonify({'error': 'Invalid amount'}), 400
        
        # Validate date
        if not validate_date(data['due_date']):
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        # Check if unit exists and user has access
        unit = Unit.query.get(data['unit_id'])
        if not unit or unit.tenant_id != current_user_id:
            return jsonify({'error': 'Unit not found or access denied'}), 404
        
        # Process payment based on method
        if data['payment_method'] == 'credit_card':
            # Process with Stripe
            try:
                payment_intent = stripe.PaymentIntent.create(
                    amount=int(float(data['amount']) * 100),  # Convert to cents
                    currency='usd',
                    metadata={'user_id': current_user_id, 'unit_id': data['unit_id']}
                )
                transaction_id = payment_intent.id
                status = 'completed' if payment_intent.status == 'succeeded' else 'pending'
            except stripe.error.StripeError as e:
                return jsonify({'error': f'Payment processing failed: {str(e)}'}), 400
        else:
            # For other payment methods, mark as pending
            transaction_id = None
            status = 'pending'
        
        # Create payment record
        payment = Payment(
            user_id=current_user_id,
            unit_id=data['unit_id'],
            amount=data['amount'],
            payment_type=data['payment_type'],
            payment_method=data['payment_method'],
            status=status,
            transaction_id=transaction_id,
            description=data.get('description'),
            due_date=datetime.strptime(data['due_date'], '%Y-%m-%d').date(),
            paid_date=datetime.utcnow() if status == 'completed' else None
        )
        
        db.session.add(payment)
        db.session.commit()
        
        return jsonify({
            'message': 'Payment created successfully',
            'payment': payment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/<int:payment_id>', methods=['GET'])
@jwt_required()
@tenant_required
def get_payment(payment_id):
    """Get specific payment details"""
    try:
        current_user_id = get_jwt_identity()
        payment = Payment.query.filter_by(id=payment_id, user_id=current_user_id).first()
        
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        return jsonify({
            'payment': payment.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/scheduled', methods=['GET'])
@jwt_required()
@tenant_required
def get_scheduled_payments():
    """Get scheduled payments for current user"""
    try:
        current_user_id = get_jwt_identity()
        scheduled_payments = ScheduledPayment.query.filter_by(
            user_id=current_user_id, 
            is_active=True
        ).all()
        
        return jsonify({
            'scheduled_payments': [payment.to_dict() for payment in scheduled_payments]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/schedule', methods=['POST'])
@jwt_required()
@tenant_required
@validate_json
@handle_errors
def schedule_payment():
    """Schedule a recurring payment"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['amount', 'payment_type', 'payment_method', 'unit_id', 'frequency', 'start_date']
        missing_fields = []
        for field in required_fields:
            if not data.get(field):
                missing_fields.append(field)
        
        if missing_fields:
            return jsonify({'error': f'Missing required fields: {", ".join(missing_fields)}'}), 400
        
        # Validate amount
        if not validate_amount(data['amount']):
            return jsonify({'error': 'Invalid amount'}), 400
        
        # Validate dates
        if not validate_date(data['start_date']):
            return jsonify({'error': 'Invalid start date format. Use YYYY-MM-DD'}), 400
        
        if data.get('end_date') and not validate_date(data['end_date']):
            return jsonify({'error': 'Invalid end date format. Use YYYY-MM-DD'}), 400
        
        # Check if unit exists and user has access
        unit = Unit.query.get(data['unit_id'])
        if not unit or unit.tenant_id != current_user_id:
            return jsonify({'error': 'Unit not found or access denied'}), 404
        
        # Calculate next payment date
        start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
        if data['frequency'] == 'monthly':
            next_payment_date = start_date
        elif data['frequency'] == 'weekly':
            next_payment_date = start_date
        else:
            return jsonify({'error': 'Invalid frequency. Use monthly or weekly'}), 400
        
        # Create scheduled payment
        scheduled_payment = ScheduledPayment(
            user_id=current_user_id,
            unit_id=data['unit_id'],
            amount=data['amount'],
            payment_type=data['payment_type'],
            payment_method=data['payment_method'],
            frequency=data['frequency'],
            start_date=start_date,
            end_date=datetime.strptime(data['end_date'], '%Y-%m-%d').date() if data.get('end_date') else None,
            next_payment_date=next_payment_date
        )
        
        db.session.add(scheduled_payment)
        db.session.commit()
        
        return jsonify({
            'message': 'Payment scheduled successfully',
            'scheduled_payment': scheduled_payment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/scheduled/<int:scheduled_id>', methods=['DELETE'])
@jwt_required()
@tenant_required
def cancel_scheduled_payment(scheduled_id):
    """Cancel a scheduled payment"""
    try:
        current_user_id = get_jwt_identity()
        scheduled_payment = ScheduledPayment.query.filter_by(
            id=scheduled_id, 
            user_id=current_user_id
        ).first()
        
        if not scheduled_payment:
            return jsonify({'error': 'Scheduled payment not found'}), 404
        
        scheduled_payment.is_active = False
        db.session.commit()
        
        return jsonify({
            'message': 'Scheduled payment cancelled successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/balance', methods=['GET'])
@jwt_required()
@tenant_required
def get_balance():
    """Get current balance and payment summary"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get user's units
        units = Unit.query.filter_by(tenant_id=current_user_id).all()
        
        balance_info = []
        for unit in units:
            # Calculate total rent due
            total_rent = float(unit.rent_amount) if unit.rent_amount else 0
            
            # Calculate total paid
            total_paid = db.session.query(db.func.sum(Payment.amount))\
                .filter_by(user_id=current_user_id, unit_id=unit.id, status='completed')\
                .scalar() or 0
            
            balance = total_rent - total_paid
            
            balance_info.append({
                'unit_id': unit.id,
                'unit_number': unit.unit_number,
                'rent_amount': float(unit.rent_amount) if unit.rent_amount else 0,
                'total_paid': float(total_paid),
                'balance': float(balance)
            })
        
        return jsonify({
            'balance_info': balance_info
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500 
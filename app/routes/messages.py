from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.message import Message
from app.models.user import User
from app.utils.decorators import validate_json, handle_errors, tenant_required

messages_bp = Blueprint('messages', __name__)

@messages_bp.route('/', methods=['GET'])
@jwt_required()
@tenant_required
def get_messages():
    """Get messages for current user"""
    try:
        current_user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        message_type = request.args.get('type', 'all')  # all, sent, received
        
        if message_type == 'sent':
            messages = Message.query.filter_by(sender_id=current_user_id)
        elif message_type == 'received':
            messages = Message.query.filter_by(recipient_id=current_user_id)
        else:
            messages = Message.query.filter(
                (Message.sender_id == current_user_id) | 
                (Message.recipient_id == current_user_id)
            )
        
        messages = messages.order_by(Message.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'messages': [message.to_dict() for message in messages.items],
            'total': messages.total,
            'pages': messages.pages,
            'current_page': messages.page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@messages_bp.route('/', methods=['POST'])
@jwt_required()
@tenant_required
@validate_json
@handle_errors
def send_message():
    """Send a new message"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['recipient_id', 'message']
        missing_fields = []
        for field in required_fields:
            if not data.get(field):
                missing_fields.append(field)
        
        if missing_fields:
            return jsonify({'error': f'Missing required fields: {", ".join(missing_fields)}'}), 400
        
        # Check if recipient exists
        recipient = User.query.get(data['recipient_id'])
        if not recipient:
            return jsonify({'error': 'Recipient not found'}), 404
        
        # Create message
        message = Message(
            sender_id=current_user_id,
            recipient_id=data['recipient_id'],
            subject=data.get('subject'),
            message=data['message'],
            parent_message_id=data.get('parent_message_id')
        )
        
        db.session.add(message)
        db.session.commit()
        
        return jsonify({
            'message': 'Message sent successfully',
            'message_data': message.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@messages_bp.route('/<int:message_id>/read', methods=['POST'])
@jwt_required()
@tenant_required
def mark_message_read(message_id):
    """Mark message as read"""
    try:
        current_user_id = get_jwt_identity()
        message = Message.query.filter_by(
            id=message_id, 
            recipient_id=current_user_id
        ).first()
        
        if not message:
            return jsonify({'error': 'Message not found'}), 404
        
        message.mark_as_read()
        
        return jsonify({
            'message': 'Message marked as read'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500 
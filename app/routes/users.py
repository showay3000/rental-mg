from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.utils.decorators import validate_json, handle_errors, landlord_required

users_bp = Blueprint('users', __name__)

@users_bp.route('/tenants', methods=['GET'])
@jwt_required()
@landlord_required
def get_tenants():
    """Get tenants for current landlord"""
    try:
        current_user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # Get tenants who are renting units from this landlord
        tenants = User.query.join(User.tenant_units).join(User.landlord_properties)\
            .filter(User.role == 'tenant')\
            .filter(User.landlord_properties.any(landlord_id=current_user_id))\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'tenants': [tenant.to_dict() for tenant in tenants.items],
            'total': tenants.total,
            'pages': tenants.pages,
            'current_page': tenants.page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500 
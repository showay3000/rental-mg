from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.property import Property, Unit
from app.models.user import User
from app.utils.decorators import validate_json, handle_errors, landlord_required
from app.utils.validators import validate_amount

properties_bp = Blueprint('properties', __name__)

@properties_bp.route('/', methods=['GET'])
@jwt_required()
@landlord_required
def get_properties():
    """Get properties for current landlord"""
    try:
        current_user_id = get_jwt_identity()
        properties = Property.query.filter_by(landlord_id=current_user_id, is_active=True).all()
        
        return jsonify({
            'properties': [property.to_dict() for property in properties]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@properties_bp.route('/<int:property_id>/units', methods=['GET'])
@jwt_required()
@landlord_required
def get_units(property_id):
    """Get units for a specific property"""
    try:
        current_user_id = get_jwt_identity()
        
        # Check if property belongs to current user
        property_obj = Property.query.filter_by(id=property_id, landlord_id=current_user_id).first()
        if not property_obj:
            return jsonify({'error': 'Property not found'}), 404
        
        units = Unit.query.filter_by(property_id=property_id, is_active=True).all()
        
        return jsonify({
            'units': [unit.to_dict() for unit in units]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500 
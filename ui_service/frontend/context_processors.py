def user_role(request):
    """Add user role to template context"""
    role = None
    if request.user.is_authenticated:
        role = request.session.get('user', {}).get('role', 'LECTEUR')
    return {
        'user_role': role
    }

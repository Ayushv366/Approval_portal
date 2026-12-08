def role_context(request):
    user = getattr(request, 'user', None)
    role = None
    if user and user.is_authenticated:
        role = getattr(user, 'role', None)
    return {'current_role': role}

def get_auth_service(request: Request, db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(db, jwt_service, UserEventPublisher(request.app.state.producer))

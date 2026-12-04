    def __init__(self, db: AsyncSession, jwt_service: JwtService, events: UserEventPublisher):
        self.db = db
        self.jwt_service = jwt_service
        self.events = events

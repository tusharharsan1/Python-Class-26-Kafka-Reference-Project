        await self.events.user_registered(user)  # first the save, then the event
        return user

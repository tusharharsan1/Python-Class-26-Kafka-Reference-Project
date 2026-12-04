# The files of the Kafka class

Put this folder `given/` **next to** the folder of your user service, and copy `starter/notification-service` next to it too:

```
shopnest/
  user-auth-service/       your own user service, from the OAuth class
  notification-service/    copied from given/starter/
  given/                   this folder
```

| Folder | What it is | When |
|---|---|---|
| `starter/` | The `requirements.txt` of the user service with one new package, and the notification service without its `main.py` | Copied before class |
| `pieces/` | Whole files, in the order of the class | Pasted in class, one at a time |
| `typed/` | The answers of the boxes that are typed in class | When you are behind |
| `apply.sh` | A shortcut that copies the pieces of one part at once | Only when you are late |

## Where each piece goes

| Part | Open this file | Paste it into | In class |
|---|---|---|---|
| 7 | `pieces/01-users-app-core-config.py` | user service, `app/core/config.py` | typed (`typed/01-config.py`) |
| 7 | `pieces/02-users-app-core-kafka.py` | user service, `app/core/kafka.py` (new) | pasted |
| 7 | `pieces/03-users-app-main.py` | user service, `app/main.py` | typed (`typed/02-main.py`) |
| 8 | `pieces/04-users-app-events.py` | user service, `app/events.py` (new) | typed (`typed/03-events.py`) |
| 8 | `pieces/05-users-app-services-user_events.py` | user service, `app/services/user_events.py` (new) | pasted |
| 8 | `pieces/06-users-app-services-auth_service.py` | user service, `app/services/auth_service.py` | typed (`typed/04` and `05`) |
| 8 | `pieces/07-users-app-core-security.py` | user service, `app/core/security.py` | typed (`typed/06-security.py`) |
| 9 | `pieces/08-notification-app-main.py` | notification service, `app/main.py` (new) | pasted |
| 11 | `pieces/09-notification-app-main.py` | notification service, `app/main.py` | pasted (the new part is in `typed/07` and `08`) |
| 12 | `pieces/10-notification-app-main.py` | notification service, `app/main.py` | typed (`typed/09`, `10` and `11`) |

A piece is always the finished file at the end of its part, so pasting a whole piece is always safe.

The shortcut does the same. Run it inside the folder of the service:

```bash
bash ../given/apply.sh 7      # or 8, in the user service
bash ../given/apply.sh 9      # or 11, or 12, in the notification service
```

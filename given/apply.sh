#!/bin/bash
# A shortcut for when you are late. It copies the same files that the script tells you to paste, all at once.
# The folder given/ stands next to your two services. Run the script inside the folder of one service:
#   in the user service:          bash ../given/apply.sh 7     as it is at the end of Part 7  (the settings, the producer, main.py)
#                                 bash ../given/apply.sh 8     ... at the end of Part 8       (the event, and the signup that sends it)
#   in the notification service:  bash ../given/apply.sh 9     ... at the end of Part 9       (read, send the email, save the bookmark)
#                                 bash ../given/apply.sh 11    ... at the end of Part 11      (three tries, and the dead-letter topic)
#                                 bash ../given/apply.sh 12    ... at the end of Part 12      (one email for each event)
set -e
P="$(cd "$(dirname "$0")" && pwd)/pieces"
users()         { [ -f app/services/auth_service.py ] || { echo "Run this in the folder of the user service"; exit 1; }; }
notifications() { [ -f app/mailer.py ] || { echo "Run this in the folder of the notification service"; exit 1; }; }
seven() { cp "$P/01-users-app-core-config.py" app/core/config.py
          cp "$P/02-users-app-core-kafka.py"  app/core/kafka.py
          cp "$P/03-users-app-main.py"        app/main.py; }
case "$1" in
  7)  users; seven; echo "ok: app/core/config.py, app/core/kafka.py, app/main.py" ;;
  8)  users; seven
      cp "$P/04-users-app-events.py"                app/events.py
      cp "$P/05-users-app-services-user_events.py"  app/services/user_events.py
      cp "$P/06-users-app-services-auth_service.py" app/services/auth_service.py
      cp "$P/07-users-app-core-security.py"         app/core/security.py
      echo "ok: Part 7, app/events.py, app/services/user_events.py, app/services/auth_service.py, app/core/security.py" ;;
  9)  notifications; cp "$P/08-notification-app-main.py" app/main.py; echo "ok: app/main.py" ;;
  11) notifications; cp "$P/09-notification-app-main.py" app/main.py; echo "ok: app/main.py" ;;
  12) notifications; cp "$P/10-notification-app-main.py" app/main.py; echo "ok: app/main.py" ;;
  *)  echo "usage: bash ../given/apply.sh 7 | 8 (user service)   9 | 11 | 12 (notification service)"; exit 1 ;;
esac

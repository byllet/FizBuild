#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
gateway_url=$(.venv/bin/python -c 'from config import settings; print(settings.gateway.url)')

printf 'assignment=21 student=7 file=nonempty  '
curl -fsS -F 'assignment_id=21' -F 'student_id=7' -F 'file=@test_files/nonempty' "$gateway_url/submissions"
printf '\n'

printf 'assignment=21 student=8 file=one-empty.zip  '
curl -fsS -F 'assignment_id=21' -F 'student_id=8' -F 'file=@test_files/one-empty.zip' "$gateway_url/submissions"
printf '\n'

printf 'assignment=22 student=7 file=empty.zip  '
curl -fsS -F 'assignment_id=22' -F 'student_id=7' -F 'file=@test_files/empty.zip' "$gateway_url/submissions"
printf '\n'

printf 'assignment=22 student=9 file=two-nonempty.zip  '
curl -fsS -F 'assignment_id=22' -F 'student_id=9' -F 'file=@test_files/two-nonempty.zip' "$gateway_url/submissions"
printf '\n'

printf '\nreport assignment=21  '
curl -fsS "$gateway_url/assignments/21/reports"
printf '\n'

printf '\nreport assignment=22  '
curl -fsS "$gateway_url/assignments/22/reports"
printf '\n'

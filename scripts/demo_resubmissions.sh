#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
gateway_url=$(.venv/bin/python -c 'from config import settings; print(settings.gateway.url)')

printf 'assignment=23 student=7 file=empty.txt  '
curl -fsS -F 'assignment_id=23' -F 'student_id=7' -F 'file=@test_files/empty.txt' "$gateway_url/submissions"
printf '\n'

printf 'assignment=23 student=7 file=mixed.zip  '
curl -fsS -F 'assignment_id=23' -F 'student_id=7' -F 'file=@test_files/mixed.zip' "$gateway_url/submissions"
printf '\n'

printf 'assignment=23 student=7 file=two-empty.zip  '
curl -fsS -F 'assignment_id=23' -F 'student_id=7' -F 'file=@test_files/two-empty.zip' "$gateway_url/submissions"
printf '\n'

printf 'assignment=23 student=8 file=one-empty.zip  '
curl -fsS -F 'assignment_id=23' -F 'student_id=8' -F 'file=@test_files/one-empty.zip' "$gateway_url/submissions"
printf '\n'

printf 'assignment=24 student=7 file=two-nonempty.zip  '
curl -fsS -F 'assignment_id=24' -F 'student_id=7' -F 'file=@test_files/two-nonempty.zip' "$gateway_url/submissions"
printf '\n'

printf '\nhistory assignment=23  '
curl -fsS "$gateway_url/assignments/23/submissions"
printf '\n'

printf '\nreport assignment=23  '
curl -fsS "$gateway_url/assignments/23/reports"
printf '\n'

printf '\nreport assignment=24  '
curl -fsS "$gateway_url/assignments/24/reports"
printf '\n'

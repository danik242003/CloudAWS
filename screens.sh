tmux new -d -s s3 "python3 validator.py; bash"
tmux split-window -t s3 "watch -n 5 aws s3 ls s3://$BUCKET/alerts/"
tmux split-window -t s3 bash
tmux select-layout -t s3 even-vertical
tmux attach -t s3

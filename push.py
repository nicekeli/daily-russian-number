name: daily-russian-number-push

on:
  schedule:
    # 北京时间 08:30 -> UTC 00:30
    - cron: '30 0 * * *'
    # 北京时间 09:00 -> UTC 01:00
    - cron: '0 1 * * *'
    # 北京时间 17:30 -> UTC 09:30
    - cron: '30 9 * * *'
    # 北京时间 18:00 -> UTC 10:00
    - cron: '0 10 * * *'

  workflow_dispatch:
    inputs:
      mode:
        description: 'question 或 answer'
        required: true
        default: 'question'
      batch:
        description: 'am 或 pm'
        required: true
        default: 'am'

jobs:
  push:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Set mode and batch
        run: |
          if [ "${{ github.event_name }}" = "workflow_dispatch" ]; then
            echo "MODE=${{ github.event.inputs.mode }}" >> $GITHUB_ENV
            echo "BATCH=${{ github.event.inputs.batch }}" >> $GITHUB_ENV
          else
            case "${{ github.event.schedule }}" in
              '30 0 * * *')
                echo "MODE=question" >> $GITHUB_ENV
                echo "BATCH=am" >> $GITHUB_ENV
                ;;
              '0 1 * * *')
                echo "MODE=answer" >> $GITHUB_ENV
                echo "BATCH=am" >> $GITHUB_ENV
                ;;
              '30 9 * * *')
                echo "MODE=question" >> $GITHUB_ENV
                echo "BATCH=pm" >> $GITHUB_ENV
                ;;
              '0 10 * * *')
                echo "MODE=answer" >> $GITHUB_ENV
                echo "BATCH=pm" >> $GITHUB_ENV
                ;;
              *)
                echo "Unknown schedule"
                exit 1
                ;;
            esac
          fi

      - name: Push to WeChat via ServerChan
        env:
          SERVERCHAN_SENDKEY: ${{ secrets.SERVERCHAN_SENDKEY }}
        run: python push.py

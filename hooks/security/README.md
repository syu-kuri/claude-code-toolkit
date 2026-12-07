# Destructive command guard

macOS/Linux向け。Python 3およびClaude Code v2.1.295以降を使用する。

1. destructive-command-guard.py を ~/.claude/hooks/ にコピーする。
2. destructive-command-guard.settings.json の hooks.PreToolUse の項目を ~/.claude/settings.json にマージする。既存設定を上書きしない。
3. rules/destructive-operations.md を ~/.claude/rules/ にコピーする。
4. Claude Codeを再起動し、/hooks で登録を確認する。

安全のため、初期版は通常のrmも含めて直接のrm表記を保守的に拒否する。引用内の言及も誤検知する場合がある。正常終了は通常の権限判定に委ね、許可を上書きしない。解析エラーは終了コード2、起動失敗やタイムアウトはonFailureで拒否する。

文字列検査は完全なシェル解析ではない。動的なコマンド生成、間接的な実行、別ツール・別言語による削除は防ぎ切れない。OS権限、Claude Codeのサンドボックス、バックアップと併用する。Windows PowerShellは対象外。

テストではJSON入力をスクリプトに渡して終了コードだけを検査する。危険なコマンドを実行しない。

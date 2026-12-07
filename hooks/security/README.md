# Destructive command guard

macOS/Linux向け。Python 3およびClaude Code v2.1.295以降を使用する。

1. destructive-command-guard.py を ~/.claude/hooks/ にコピーする。
2. destructive-command-guard.settings.json の hooks.PreToolUse の項目を ~/.claude/settings.json にマージする。既存設定を上書きしない。
3. rules/destructive-operations.md を ~/.claude/rules/ にコピーする。
4. Claude Codeを再起動し、/hooks で登録を確認する。

## Policy

直接のrmおよびsudo rmについて、ホーム直下の項目、その外側の全領域、重要なホーム内設定領域を保護する。ホーム内の2階層目以降の通常の対象は通常の権限判定に委ねる。相対パスはHook入力のcwdを使い、正規化とシンボリックリンク解決の双方を検査する。複合コマンド、グロブ、変数展開、未対応オプションなど解析が曖昧なrmは拒否する。rm . と rm .. はHookを通過してもOS側が拒否する場合がある。sudoを自動承認しない。

文字列検査は完全なシェル解析ではない。動的なコマンド生成、間接的な実行、別ツール・別言語による削除、競合によるパス変更は防ぎ切れない。OS権限、Claude Codeのサンドボックス、バックアップと併用する。Windows PowerShellは対象外。ホーム外の作業ディレクトリも初期設定では削除を許可しない。

テストではJSON入力をスクリプトに渡して終了コードだけを検査する。危険なコマンドを実行しない。

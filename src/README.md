# CP-005　Python 3.10以上

リポジトリ直下で実行。基本処理は標準ライブラリのみ。

- python3 -m src.characters で[人物設定との結合](../docs/CHARACTER_HANDOFF.md)を検査。
- python3 -m unittest discover -s tests で受入試験と連携検査。
- python3 -m src.simulate > docs/matches.csv で対戦表を再生成。python3 tools/summarize_matches.py で集計。[結果と限界](../docs/CP005.md)。

engine.play は順序確定済みの山と2人の方策を受け、盤面・各ラウンド履歴・残り山を返す。S000は各盤面の基本産出に含める。各方策はpickで手札内の添字、keepで加入予定ID列、targetで支払い先のIDと資源の組を返す。通常資源でNoneは余剰、万能でNoneは持越し。万能は計画または各生産ステップの通常資源配置後に使用する試作順。内部方策は状態を書き換えない前提。手動試遊は src.table、オンライン対戦は未実装。

2〜5人用の試験では同方向に回す。実行方法は[性能共有試験](../docs/TEMPLATE_RESULTS.md)参照。

C2検査は python3 -m src.c2_audit > docs/c2_audit.csv、集計は python3 tools/c2_summary.py。試遊UIは各リクエストで山順と選択履歴を再生するローカルの試作。ブラウザの戻る操作で分岐可能。公開対戦向けの履歴保護はない。

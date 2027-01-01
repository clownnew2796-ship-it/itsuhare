# イツハレ (ITSUHARE)

美少女収集・ドラフト・拡大再生産を融合する独立ボードゲーム。200枚を先行設計し、60枚で基本動作を検証する。

開発中・未プレイテスト。GitHubを正式原本とする。公開運用（ユーザー了承）。ライセンス未決定。

Codexは AGENTS.md、PROJECT_CHARTER.md、DESIGN_MASTER.md、DEVELOPMENT_STATUS.md、TASK_QUEUE.md の順に参照する。ARCANA 100 / MYTHICA FRONTIERとは別作品。

[企画室との連携](docs/CHARACTER_HANDOFF.md) ・ [CP-005 自動対戦結果](docs/CP005.md) ・ [検査手順](src/README.md)

## C2 試遊版
Python 3.10以上でリポジトリ直下から `python3 -m src.table` を実行し、同じ端末で http://127.0.0.1:8080/ を開く。固定点優先CPUとの2人戦。新規対戦は新しい山順、終了後は同じ山順で再試行できる。試験用の仮名と仮図柄を使用。[カード4案・操作と検証](docs/CARD_STUDIES.md) ・ [資源の流れと比較結果](docs/C2_FLOW.md)

# 意思決定・変更履歴
- D001 確定: 総合開発指示書V1.0（ユーザー提示）。
- D002 更新: 独立itsuhare、当初非公開推奨→ユーザー了承により公開運用。ライセンス未決定。
- D003 暫定: AGENTS、仕様・進捗・変更履歴管理。
- D004 暫定: 性能IDとアートIDの分離。
- D005 暫定: 2人×4R×7枚、60枚、初期勢力別枠。
- D006 暫定: 5資源・初期生産2/1/1/0/0。
- D007 暫定: 残余5→万能1、未完成持越し、再資源化不可。
- D008 旧案: 人物/施設倍率。D010/D011で置換。
- D009 暫定: 倍率生産・加入/競争/協力報酬は固定生産基準から保留。
- D010 確定ユーザー方針: 全ドラフトカード女性キャラクター、施設単独廃止。加入に用語統一。
- D011 暫定: 所属総数倍率×1を終盤2枚。
- D012 暫定: 60枠と内部評価係数、単一固定生産。
- D013 更新: 縦型63×88mm仮、旧中央配置→下端生産、左下得点/必要分類。ユーザー指摘により重ね置き視認性を要件化。寸法未検証。
- D014 候補: 現代＋ファンタジーの現代魔導文明、資源名・5属性・種族配分を再検討。
- D015 候補: 分類倍率、幹部/スポンサー、加入時・最多生産報酬を再検討。旧基準と比較。
- D016 候補: 種族参照は少数得点カードで試験する案。種族固有ルールは原則不採用。
- D017 運用: Codexへ開発重心を移し、GitHubを正式原本、ChatGPTを企画・研究・監査に使用。Codex環境接続は未確認。
変更ごとに前後・理由・影響ファイル・テスト・承認状況を記録。

- D018 作業記録（採否変更なし） 旧詳細未移管のため空の実カード配列を維持し、別途60設計枠を再構成。AUDIT_CP003_5.md、data/README.md、data/slots_v0.2.json、tests/check_slots.py、TASK_QUEUE.md、DEVELOPMENT_STATUS.md と本履歴を更新。枠照合・配分集計通過。個別割当と比較条件は未承認、ゲーム試験未実施。

- D019 試作　画風比較のため assets/elf に4原画・プロンプト・評価・合成PDFと生成コードを追加。ART_GUIDELINES と進捗・タスクを更新。縮小表示を検査。実印刷未実施、採用保留。

- D020 ユーザー指示で過剰な装飾を避け人物中心へ変更。ART_GUIDELINES.md、assets/everyday、進捗・タスクを更新。3案縮小確認済み。B推奨は暫定。世界観・画風は未確定。性能・ルール変更なし。

- D021 ユーザー指定の添付1を描画基準に採用し添付2を除外。日常表現と描画品質を両立するため ART_GUIDELINES.md と assets/everyday の共通文・除外文を更新。旧文を隔離。3人の試作と縮小検査を記録。進捗・タスク更新。個別絵と量産は未承認。

- D022 ゲーム性監査。配札と連鎖・得点の条件を GAMEPLAY_AUDIT.md、tests/gameplay_audit.py に記録。進捗・タスク更新。配札計算と枠照合のみ実施。ルール・性能の変更なし。

- D023 ユーザー指示で200枚全体設計を先行、60枚で動作確認。150枚は中間比較。README、ROADMAP、DESIGN_MASTER、CARD_DESIGN、data、tools/build_pool.py、tests/check_pool.py、進捗・タスクを更新。配分・仮性能は未承認。静的検査済み。基本ルール・アート変更なし。
- D024 制作方針（ユーザーの左画像方向への修正希望に基づく、再現性未検証）: 日常的な衣装・自然な仕草と美少女ゲームCGの描画品質を両立。平坦な作画と過剰な装飾の両方を避ける。ART_GUIDELINES.md・共通プロンプトを整備。参考画像は権利未確認のため公開登録しない。試験3人・小ロット10枚は暫定提案。性能・世界観の承認状態は変更なし。
- D025 ユーザー評価に基づく制作方針V1.1: 第1〜5回の個別採否を記録。第4回の「リアル寄りは苦手」、第3回の顔への指摘、第5回全4件採用を踏まえ、非写実的なアニメ顔・瞳・表情を優先し、線・塗り・人物デザインの幅を許容する。具体的な顔タイプ分類・試験は暫定。影響: ART_GUIDELINES.md、AGENTS.md、共通プロンプト、評価記録、試験手順、進捗・タスク。生成・カード合成未検証。第三者画像実体の登録なし。ゲーム仕様変更なし。

- D026 PR #6（87caff2）のD018/019をD024/025として取り込み、既存D018〜023を保持。ART_GUIDELINES、AGENTS、prompts、assets/references、docs/ART_STYLE_TRIALを統合。assets/everydayの旧文は試験履歴に隔離し共通パスを正本にリンク。assets/trial11で3点の生成・縮小・合成を確認。進捗・タスク更新。今回の顔評価・採否未確定。
- D027 T02の作画への懸念を試験記録と試験手順に反映。箇所と採否は未指定。差分確認のみ。

- D028 企画室との分担を反映。docs/CHARACTER_HANDOFF.md と src/characters.py に承認優先の表示案を用意。CP-005の2人用処理と自動対戦を src/、tests/、tools/summarize_matches.py、docs/CP005.md、docs/matches.csv に追加。AGENTS、README、DESIGN_MASTER、進捗・タスクを更新。21件通過。人物未受領。試験方策・連携形式は暫定。ゲーム仕様・性能・画像は変更なし。

- D029 PR #10 242e08eの企画資料と独立台帳を無変更で受領。src/characters.pyとdocs/CHARACTER_HANDOFF.mdで個別承認に対応。src/engine.py、src/experiment.py、tests/test_cp006.py、docs/CP006.mdと対戦CSV、進捗・タスクを更新。27件通過。正式採用なし、性能変更なし。

- D030 PR #10 fbdd6b6の比較提案を受領。data/profiles、tools/build_templates.py、srcのドラフト拡張と比較処理、tests/test_templates.py、docsの集計・対戦記録を追加。29件通過。100種類を試遊候補に推奨、未承認。原本・人物・ルールの変更なし。

- D031 B2/C2の独立割当、src/retest系・比較処理・生成ツール・検査とdocs/RETEST.md、対戦CSV、集計を追加。候補20件の元性能維持とR2/R3切替を再試験。30件通過。C2は試遊候補のみ。

- D032 C2の資源利用を追跡。src/c2_audit.py、tools/c2_summary.py、docs/C2_FLOW.md、CSVを追加。src/engine.pyの試験盤面とステップ通知を拡張。src/table.pyにローカル試遊、tests/test_c2.pyと説明・進捗・タスクを更新。33件通過。比較条件は未承認で原本不変。

- D033 カード4案をT01で比較。得点と生産を区別しやすいBを試遊画面だけに仮適用。src/cards_ui.py、src/table.py・css・js、tools/proof_cards.py、tools/check_table.py、assets/layout、docs/CARD_STUDIES.mdと案内を更新。性能・人物原本・ルール変更なし。

- D034 B案で3人の構図差を検査。src/cards_ui.py、src/table.py、tools/proof_portraits.py、assets/layout/portraits.*、docs/CARD_STUDIES.mdを更新。試験画面限定。採用・性能変更なし。

- D035 CP-003.6 仮説検証。AUDIT_CP003_5、CARD_DESIGN、docs/CP0036.md、評価・集計CSV、data/evaluation.schema.json、data/profiles/cp0036.json、src/balance36.py、tests/test_balance36.pyと進捗・タスクを更新。初動と戦略差を分離。37件通過、4800戦。原本と承認状態を維持。

- D036 CP-M01 統括案。docs/CP-M01.md、DEVELOPMENT_STATUS.md、TASK_QUEUE.md、本履歴を更新。主系列と草稿の重複を分離し、試遊C2・対照B2、意匠Bは暫定。37件通過。AI比較は計画のみ。仕様採否・人物・実装・main変更なし。

- D037 CP-003.7　src/engine.pyの閾値を盤面別に分離。src/audit37.py・report37.py・tables37.py、tests/test_audit37.py・check_audit37.py、docs/CP0037.mdとcp0037配下、進捗と課題を更新。加入・資源化の排他性と得点転換を3,360試合で再監査。43件通過。試験限定、採否変更なし。

- D038 CP-M02監査提案（採否変更なし）。#21/#10/#20の固定コミットを照合、200ID・代表20・W2S3 B/C/D・W4ABC・B1Cの差分を独立静的検査。実効性能100/100/106/111。docs/CP-M02_PROFILE_GATE.md に比較ゲートと保留条件を記録。新規対戦・正式採用・main統合なし。

- D039 G1部分実施。C2 200枚一致、同一56IDの2戦16期席ログのハッシュ一致。JS計測用配札統一・ログコピー、再現ハーネス追加。リポジトリ全体の実行・43件再検査・G1完了は保留。

- D040 G1拡張30戦240期席のハッシュ一致、独立JSによるG2探索288+2160戦。D10は初動改善の第一比較候補。B10/R2/C2の採用・正式G1/G2は保留。詳細CP-M02_G2_EXPLORATION.md。

- D041 G3a探索: 緑余剰原因360戦、中盤供給/終盤需要1440戦、低コスト供給960戦。G3Eは次回独立比較候補、G3S/D/SD保留。第2期固定切替と動的の差を確認できず。正式採用なし。詳細 docs/CP-M02_G3_GREEN_CIRCULATION.md。

- D042 G3b探索: G3E再検証とW5固定数値2160戦、条件得点1440戦。G3E独立候補維持、W5PK・W5T保留、単色倍率/五色セットは成立難度を再設計。W6中型出口と下限付き条件得点の独立比較を提案。正式採用なし。docs/CP-M02_G3B_STRONG_CARDS.md。

- D043 G3c探索: W6CORE/W6F/黄単色/W5Fを1600戦、W6T上限調整を別960戦比較。収集方策を追加。W6Tを第一比較候補、W6Fを感度対照。収集の優位と正式採用は未確定。docs/CP-M02_G3C_COLLECTION.md。

- D044 G3d探索: 黄の固定/単色/二色/三色1920戦、属性倍率生産960戦、R4初期勢力2040戦。黄混合案は未試験、倍率生産保留、初期勢力共通生産を起点に固有得点上限を再調整。正式採用なし。docs/CP-M02_G3D_YELLOW_PRODUCTION_LEADERS.md。

- D045 G3e探索: 初期勢力全45組2700戦、黄混合/G3E/W6T統合800戦。R4T候補維持、山群依存を確認。COMBOを次の統合試遊候補、G3E対照維持。R4Tとの合成・正式採用なし。docs/CP-M02_G3E_INTEGRATION.md。

- D046 G3f探索: 4方策全6組1080戦、2〜5人配札比較280戦、既存R4T900戦を得点指標のため再実行。COMBOの資源余剰改善再現、勝率/得点率/属性直接得点/勢力寄与率を分離。D10採用は承認待ち。docs/CP-M02_G3F_METRICS.md。

- D047 G3h: ユーザー指示によりイツワンの長所・大量得点の爽快感を設計目標へ追加。H24/H32/H24P 640戦、功績点A1/A2 480戦。H32有力候補、A2最高85点だが生産優位のため保留。数値・追加ルール正式採用なし。docs/CP-M02_G3H_HIGH_SCORE.md。

- D048 G3i探索: H32/CAP/END/MIX 640戦、MIX/X5/X5L 480戦。功績1期上限2点、終局達成、倍率出口6→11枚を比較。X5最高91点、大型複数成立12.19%。X5Lカード主体候補。追加ルール・数値の正式採用なし。docs/CP-M02_G3I_ACHIEVEMENTS.md。

- D049 G3j探索: 加入報酬・功績倍率・属性倍率生産を試験実装、640戦＋強化/上限撤廃512戦。MPLUS初の101点、JPLUS加入報酬候補、倍率生産保留。数値・追加ルール正式採用なし。docs/CP-M02_G3J_MISSING_MECHANICS.md。

- D050 G3k探索: 共通達成分離640戦、コンボAI448戦、功績倍率の上振れ512戦。MPLUS最高116、M4最高119、M4N平均64.01/最高117。倍率×4は固定型に対する生産優位懸念で保留。NOSET簡潔化候補。正式採用なし。docs/CP-M02_G3K_SCORE_TAIL.md。

- D051 G3l探索: カード性能MPLUS固定で全マスク/盤面評価/支払優先AIを比較576戦。改良型の旧4方策への優位を別山で再確認。planner/priority直接差は未確定、両方候補。カード数値変更・正式採用なし。docs/CP-M02_G3L_PLANNING_AI.md。

- D052（提案・未承認）CP-007カード制作ロードマップ: 性能・人物原画・UIを並行し、画風/人物/実寸確認→10枚小ロット→先行60枚→実卓・仕様凍結→残り140枚→印刷出力。D7/D10必要枚数を区別。正式採用・生成・原本仕様変更なし。docs/CP-007_CARD_PRODUCTION_ROADMAP.md。

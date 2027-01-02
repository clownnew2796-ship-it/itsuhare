# キャラクター企画室 CP-CHAR-001/002（候補・未承認）
担当: 世界観、人物、名称、外見、関係性、フレーバー、人物別プロンプト。Codexは性能、ルール、検証、UI・画像制作。基点はPR #9（PR #8を含む）。ゲームID・数値・候補属性を変更しない。data/characters.jsonは独立台帳、data/characters.csvは閲覧用抜粋。承認済み名前・設定だけを表示に採用し、未承認は仮設定へフォールバック。再生成ツールの対象外とし、同期時にカードID・art_idの1対1照合を行う。種族や属性の変更が性能試験に関わる場合はCodexへ提案し、承認まで元データを維持。
参照: CHARACTER_WORLD.md、CHARACTER_NAMING.md、CHARACTER_DISTRIBUTION.md、CHARACTER_AUDIT.md、CHARACTER_DECISION_LOG.md。
工程: 基礎方針→代表20人の候補→ユーザー評価→方針修正→全200人の配置→20人単位の詳細・承認→監査→Codex連携。現在は代表20案の評価待ち。全200人一括生成・画像生成なし。
台帳: id, art_id, card_name, given_name, title, occupation, species, gender, appearance_age, actual_age（未確定null）、face_type, hair, eyes, build, height, clothes, colors, accessory, place, season_time, gesture, composition, personality, hook, bio, flavor, relations（相手ID・状態・説明）、performance_reference（元コミット・候補属性・phase・role・関係説明）、approval（名称・人物・画像を独立）、prompt（未作成null）、revision。将来読み仮名、居住地ID、所属ID、髪型/髪色分離、顔パーツ、身長数値、人物別プロンプト版を追加しスキーマを確定する。現時点は設計案、承認済み台帳ではない。

## 性能共有の比較候補
200人の独自人物は維持し、基本生産を中心に同一性能を複数人物で共有する案をCodexへ提案する。詳細は docs/CHARACTER_PERFORMANCE_TEMPLATES.md、機械可読の枠配分は data/character-performance-template-proposal.json。人物台帳に固定性能テンプレートIDは付与しない。現行性能・人物の変更なし、正式採用未決定。

## 魅力設計V0.2（候補）
日常職に限定せず、親近感・専門性・華やかさ・威厳・神秘・意外性・伝説性の7主分類を企画用に比較する。ゲーム属性ではない。docs/CHARACTER_APPEAL_DESIGN.md を参照。7人の短いサンプルはID未割当、既存20人を変更しない。ユーザー採否前の正式採用・量産なし。

## CP-CHAR-003（企画候補）
世界観・種族設計V0.3は docs/CHARACTER_WORLD_V03.md、Codex側との同期・性能差分・統合計画は docs/CHARACTER_SYNC_CP003.md を参照。既存20人を保持。世界観の方向性を承認後に人物フック・読みの再点検を行う。C100/B150は試遊候補で正式採用ではない。

## CP-CHAR-004（種族・衣装・魔法表現候補）
種族特徴、衣装・配色・魔法表現・構図、台帳追加候補、15人の種族外見補助案を docs/CHARACTER_VISUAL_SPECIES.md に整理。ART_GUIDELINES V1.1の顔の魅力最優先を維持。画像生成・既存人物台帳の改訂・性能変更なし。承認前の人物別プロンプト確定なし。

## CP-CHAR-005（代表20人の改訂案・未承認）
比較用の data/character-revision-proposal-20.json と docs/CHARACTER_REVIEW_CP005.md を追加。既存の20人を維持し、名称、読み、性格と意外性、魅力分類、種族特徴、顔・髪・衣装、場面、関係性を具体化。元台帳の代替ではなく、実行時に読み込まない。名称と人物設定を個別に評価し、ユーザー承認後に正本JSON/CSVへの反映を検討する。

## CP-CHAR-006（世界観・人物統合候補）
世界観V0.4、代表20人の願い・成果・短期協力・台詞の比較案、C2性能照合と同期条件を追加。docs/CHARACTER_WORLD_V04.md、docs/CHARACTER_INTEGRATION_V04.md、docs/CHARACTER_SYNC_CP006.md、data/character-flavor-v04-proposal.json を参照。正式採用・表示変更・人物量産・画像生成なし。

## CP-CHAR-007（文明史・伝承候補）
文明史6区分、伝承4件、社会的摩擦5件を設計し、既存20人の現在の仕事へ関連付けた。docs/CHARACTER_HISTORY_V01.md、docs/CHARACTER_WORLD_TEXTURE_V01.md、data/world-lore-v01-proposal.json を参照。全て未承認。人物・性能台帳と画像は変更しない。次工程は代表人物の魅力比較と評価方法の整備。

## CP-CHAR-008（人物魅力・嗜好比較候補）
既存7魅力系統に独立した9第一印象方向を提案。代表20人の仮タグ、既存7サンプル、6比較（文章3・画像候補3）と未評価記録を追加。docs/CHARACTER_PREFERENCE_V01.md、data/character-preference-v01-proposal.json 参照。嗜好・個別人物・画風の正式承認や200人配分変更なし。次工程は主要組織の理念。


## ATTR-001 / SYNC-001 共通属性追補
[五属性共通仕様](ATTRIBUTE_SPEC.md) を優先する。白献身・黒技巧・緑英知・黄社交・青神秘。旧分類と旧分布は比較履歴。200人の試験対応は data/character_attribute_sync_v1.json を参照。正式な個別所属・名前・職業は未承認。元台帳を書き換えない。

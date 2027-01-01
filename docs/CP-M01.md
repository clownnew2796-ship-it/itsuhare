# CP-M01　統合判断資料

## GitHubと実装の差

監査時点の main は 07e2a04（CP-003.5の設計引継ぎ）。#1〜17は全てopen、未マージ、うち草稿3件。補足#18もopen。GitHub上では各自の指定先に対して全件mergeable。相互の無競合や承認を意味しない。GitHubのPR情報と取得したheadを18件照合。ファイル数は各baseとの共通祖先からの差分で、合計には重複がある。

|PR|指定先|head|件数|変更・扱い|
|---|---|---|---:|---|
|[#1](https://github.com/clownnew2796-ship-it/itsuhare/pull/1) 草稿|main|096e121|14|A60/A200設計枠、静的検査・研究、指示書の目標変更案。別系統|
|[#2](https://github.com/clownnew2796-ship-it/itsuhare/pull/2)|main|6daa501|7|初期監査、60枠再構成・検査。#8に継承|
|[#3](https://github.com/clownnew2796-ship-it/itsuhare/pull/3)|#2|80acaec|13|エルフ4画風と実寸見本。履歴保存|
|[#4](https://github.com/clownnew2796-ship-it/itsuhare/pull/4)|#3|c4feb4f|19|日常画風3案。旧プロンプト|
|[#5](https://github.com/clownnew2796-ship-it/itsuhare/pull/5)|#4|5590bdd|26|イベントCG化と3人試作。#9が後継|
|[#6](https://github.com/clownnew2796-ship-it/itsuhare/pull/6) 草稿|main|87caff2|9|V1.1指示・評価・プロンプト。#9に全履歴あり|
|[#7](https://github.com/clownnew2796-ship-it/itsuhare/pull/7)|#5|eff8f43|5|V0.2配札と倍率の静的監査。動的検証は#11以降|
|[#8](https://github.com/clownnew2796-ship-it/itsuhare/pull/8)|#7|196807d|14|仮200枚・先頭60枚・スキーマ・検査。性能原本|
|[#9](https://github.com/clownnew2796-ship-it/itsuhare/pull/9)|#8|4af85d5|28|V1.1とT01〜03試作。#6を統合、T02保留|
|[#10](https://github.com/clownnew2796-ship-it/itsuhare/pull/10) 草稿|#9|27fca27|51|人物候補と共有案、世界観・R系提案。分割レビュー|
|[#11](https://github.com/clownnew2796-ship-it/itsuhare/pull/11)|#9|4e1d866|17|人物読取境界、2人エンジン・CP-005対戦|
|[#12](https://github.com/clownnew2796-ship-it/itsuhare/pull/12)|#11|487d407|18|人物台帳連携、CP-006計画AI。#10の242e08eまで|
|[#13](https://github.com/clownnew2796-ship-it/itsuhare/pull/13)|#12|f739c49|21|2〜5人、A/B/C/D比較。#10のfbdd6b6まで|
|[#14](https://github.com/clownnew2796-ship-it/itsuhare/pull/14)|#13|e5c5b19|15|20件を保護したB2/C2と切替試験。B/Cを比較履歴化|
|[#15](https://github.com/clownnew2796-ship-it/itsuhare/pull/15)|#14|b32f9da|12|C2余剰監査・CPU試遊。変更案は実験限定|
|[#16](https://github.com/clownnew2796-ship-it/itsuhare/pull/16)|#15|d0d2b10|15|意匠4案、比較・得点・生産UI。B暫定|
|[#17](https://github.com/clownnew2796-ship-it/itsuhare/pull/17)|#16|246dc7e|9|Bで3人の実寸・縮小・積層比較。独立見本|
|[#18](https://github.com/clownnew2796-ship-it/itsuhare/pull/18)|#17|1617178|12|対象外の補足。CP-003.6の60枚回帰・評価表|

## 統合順序案（未実行）

1. レビューの対象を #2→3→4→5→7→8→9→11→12→13→14→15→16→17 の累積履歴とする。#17を試遊再現点、#18を別の回帰試験として固定。順次統合時は親の履歴を保ち、指定先を変更するたびに差分を再確認。途中の旧プロンプトだけを制作に使わない。各PRの終了・統合はレビュー後に判断。
2. #6は#9の祖先。V1.1の共通文・除外文も一致。別途適用しない。#10の人物台帳JSON/CSVは#17・18と同一。#13は#10全体を含まない。fbdd6b6..27fca27 の56コミットは人物改訂・名簿、世界観、アイコン、初期生産、色分類、強カード、恋愛得点などの提案。#10側 docs/CHARACTER_SYNC_CP006.md を窓口に人物・表示・ルール別に差分審査。R0/R1H/R1L/R2/R3A等をC2へ読み込まない。#10の企画ゲートC2と性能C2、R2/R3案とラウンド番号を区別。
3. git merge-tree --write-tree で #1 と #17、#1 と #18 は各6件競合（CARD_DESIGN、DECISION_LOG、DESIGN_MASTER、DEVELOPMENT_STATUS、README、TASK_QUEUE）。#6・#10と#18の各組はテキスト競合なし。#1のPROJECT_CHARTERとGAME_RULESは自動併合できても60枚の位置付けが変わる。現行指示書を維持し、#1の研究・静的検査だけを既存監査と照合して不足分を提案。profile-a系の枠と#8の実カードの二重管理を避ける。#1の破棄はしない。
4. #18を親に統括文書だけを提案。統合直前にmainと各head、競合、テスト、候補20件を再照合。mainへの反映とゲーム仕様の正式承認は別に記録する。

## 仕様と運用

|区分|範囲|
|---|---|
|確定方針|PROJECT_CHARTER、D010。全配札ドラフト、女性キャラクター、加入か資源化、順次生産と同ラウンド連鎖、性能と絵の分離。種族・職業は原則フレーバー。|
|暫定共通|V0.2の4R各7枚、初期2/1/1/0/0、余剰5で万能1、固定生産、固定点と所属数倍率。60枚2人は基本動作・回帰用として継続。|
|統合試遊|#17の python3 -m src.table は200枚C2、2人対固定点CPU。/design と /portraits は試験見本。意匠B、V1.1制作基準を使用。対戦札は仮図柄。B2は自動比較用で画面切替なし。多人数は自動試験のみ。|
|未承認|C2・B2の最終採否、性能数と数値、意匠B、原画、人物名・世界観、資源変更、活動属性、追加能力、報酬、勢力。#15の報酬等は基準外。|
|未検証|排他的評価AIの効果、実卓の判断時間と再戦意欲、印刷とトークン、T02の修正、旧ZIP同一性。|

性能は data/pool200.json と data/profiles/{C2,B2}.json の割当。人物は data/characters.json を独立台帳、CSVを照合用とし、C番号で結合してA番号を検査。未承認欄は仮表示。再生成時に人物台帳を更新しない。今回の照合では両案とも200枚、コスト・生産・資源化・固定点・倍率の組がC2で100、B2で150。20件すべて原性能・ID一致、承認表示0件。人物設定は企画室、性能・検査は開発側が管理。差異は上書きせず個別報告。

## CP-M02判断用の再比較案（未実施）

[保護比較](retest_metrics.md)の2人C2固定77.5%は倍率を含む3戦略の成績。[直接比較](C2_FLOW.md)の固定87.1%は成長との120戦。成長側の余剰18.60のうち16.08は種類不一致。[60枚](CP0036.md)のPlanner固定77.58%も別母集団。勝率を混ぜて性能を調整しない。

### 変更する箇所

現行 src/experiment.py の Planner.pick は既得札全ての資源化を供給に見込み、候補の加入評価に資源化ボーナスを加える。実際の Board.plan は排他的。まず判断だけを変え、エンジン・配分・keep・targetを固定する。

- 候補1枚と既得札の集合について各札を加入予定または資源化へ一度だけ割り当てる。最大7枚で128通り。候補加入群と資源化群のそれぞれで既存の Board.preview_round を複製盤面に適用。加入札自身の資源化は禁止。未獲得札や相手の非公開情報は参照しない。
- 共通の局面評価は今期の得点差分、次期以降の残存産出、未完成の充足率、温存万能を分けて記録。既存keepの評価と同じ係数・終局処理を両群に使い、既得札だけの最良値との差を取る。候補価値は両群の最大値。資源価値の別加算なし。同値は手札順。予測と実際のkeepの不一致も記録。
- 反例テストは自分の資源化でしか自身を払えない札、同じ資源を要求する2札、資源化だけで既存予定が完成する札、万能変換、最終Rの無得点生産、盤面不変と同seed再現。違反時は勝率比較を停止。

### 試験設計

1. #15のseed 0〜59で120戦を再現して実装差を確認。別にseed 41000〜41099を各条件共通のID順シャッフルに使用。C2/B2 × 旧/新pick × 成長・固定・複合（1〜2R成長、3〜4R固定）の異戦略3組 × 席交換 ×100山で2,400戦。両席同一版、引分0.5勝。複合は切替戦略でカード役割の複合とは別。
2. 山・席・戦略・版・ID・候補別両評価・採用行動・加入時期・利用資源を保存。初回加入ゼロ、連鎖、未使用理由、直接配置率、固定/倍率点、点差、勝率、判断時間を比較。席交換平均の新旧差と山単位の95%区間を組別に示す。比較版間の違いは構成全体として解釈。
3. 両構成で固定対成長の点差が同方向に残り区間が0をまたがなければ、終盤固定点のみの感度試験を次候補にする。反転・不明確なら判断ログと別seedを優先。勝率均等化を採用条件にしない。2人で整合確認後に3〜5人と実卓へ。性能変更は別判断。

## 今回の検査

git fetch、各PRのbase...head差分・祖先確認、git merge-tree、python3 tests/check_slots.py、python3 tests/check_pool.py、python3 -m src.characters、python3 -m unittest discover -s tests（37件通過）。上記20件は src.template_trial.profile で展開し5性能項目とIDを比較。既存対戦の再集計・新規対戦・実卓は今回未実施。

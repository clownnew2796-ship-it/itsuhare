# キャラクター企画室との受け渡し案

PR #8 の200枚（196807d）と #9 の制作基準（4af85d5）を照合。C001〜C200とA001〜A200は全件対応。性能側の name、occupation、species は生成時の仮値。現行の姓20×名10は固有名部分が繰り返され、職業候補も40種。企画上の固有名重複回避・80職種目標を満たす根拠には使えない。世界観、美術コンセプト、命名方式、配分は企画候補。人物承認と画像承認を分ける。

## 分担と更新手順

1. 企画室が CHARACTER_DESIGN、CHARACTER_WORLD、CHARACTER_NAMING、CHARACTER_DISTRIBUTION、CHARACTER_AUDIT、CHARACTER_DECISION_LOG（各.md）、prompts/characters/、人物データを管理する。人物、関係、フレーバー、個別プロンプトの変更は企画側でレビュー。Codexはゲーム、性能、バランス、自動検証、レイアウト、UI、画像制作・実装と結合検査を担当。
2. 企画室は data/characters.json に一部の人物から配列で提出できる。PR #10 のオブジェクト形式を利用する。CSVは同じ承認版の照合用。承認済み行の改訂中は前版を維持し、改訂案を別ブランチで審議する。承認日時・対象・変更点を決定履歴に記録し、承認後にJSONとCSVを同時更新する。
3. Codexが python3 -m src.characters と python3 -m unittest discover -s tests を実行。承認根拠は人が履歴と照合する。エラー時は公開更新を止め旧版を維持。画像制作はV1.1に従い、画風承認前の量産なし。
4. 既存候補属性は別ファイル。表示上の種族変更や属性提案は得点・生産に反映しない。将来参照効果を試す場合はID別差分・分布と同一山順での得点影響を先に確認し、別の仕様変更として判断する。

## PR #10 実データとの接続

242e08e の独立台帳を無変更で取り込み。JSONは最上位の characters 配列、CSVは閲覧用抜粋。id を性能IDに結合し art_id を照合する。CSVは行順を問わず全掲載列を照合し related_id は先頭の関係先を扱う。全関係先IDは性能原本の範囲を確認。performance_reference の phase・role・attribute_candidate が一致しない場合は同期を停止する。性能自体は常に pool200.json を読む。

初回20件は全員未承認。20個の固有名は一意で関係先も20件内。全員の種族が仮設定と一致。職業候補40種のうち仮性能側に実在するものは39種。職業や名称の一致は要件にしない。

### 次回受領時の提案（承認操作は企画室側）

- 今回の draft_20_not_approved または draft は公開不可。部分承認時は最上位 status を mixed にし、各行の approval.name と approval.character を個別管理する。全体の approved だけでは切り替えない。
- 各状態は draft / pending / rejected / approved。名称承認は approval.name_ref、人物承認は approval.character_ref にユーザー決定の記録先を添える。承認と台帳状態が矛盾する場合や根拠が空の場合は検査エラー。記録先の内容は人が確認する。
- 名称承認で card_name、人物承認で occupation と species の表示だけを切り替える。未承認部分は仮表示。approval.art は別判定で、この処理からは画像を公開しない。種族・属性の変更案は事前に性能への影響をレビューする。旧7列案は互換用のみ。

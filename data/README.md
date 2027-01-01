# データ
cards.json は空。rules_v0.2.json は旧暫定基準。候補は別設定に分ける。CP-003の詳細スキーマ・割当CSV・検査コードは移管未完了。実データ作成前に照合または再構成する。

slots_v0.2.json は旧集計から再構成した設計枠。個別割当は固定乱数による仮置き。phase は設計時期、role は機能。cost は将来資源ID別の必要数、production は生産資源別の数量、空辞書は生産なし。null は未設計。recycle は1個得る資源、fixed_vp は固定点、count_character は所属総数係数。候補属性は別設定。S000はrules側。slot は対戦入力不可。
python3 tests/check_slots.py で再構成結果と照合。--write は枠を上書きするため実カードは cards.json で管理する。

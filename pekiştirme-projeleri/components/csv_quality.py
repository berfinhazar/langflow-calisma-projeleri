import csv
import io
import json
from collections import Counter

from lfx.custom.custom_component.component import Component
from lfx.io import MessageTextInput, Output
from lfx.schema.message import Message


class CSVQuality(Component):
    display_name = "CSV Kalite Ölçümü"
    description = "Virgülle ayrılmış veride eksikleri ve tekrarları sayar."
    icon = "table"
    name = "CSVQuality"
    inputs = [MessageTextInput(name="csv_text", display_name="CSV Metni", required=True)]
    outputs = [Output(name="report", display_name="Ölçümler", method="inspect_csv")]

    def inspect_csv(self) -> Message:
        raw = self.csv_text.removeprefix("\ufeff").strip()
        if raw.startswith("```") and raw.endswith("```"):
            raw = "\n".join(raw.splitlines()[1:-1]).strip()
        if len(raw) > 100_000:
            raise ValueError("İlk deneme için en fazla 100.000 karakterlik CSV kullan.")
        try:
            rows = [
                row for row in csv.reader(io.StringIO(raw), strict=True)
                if row
            ]
        except csv.Error:
            raise ValueError("CSV okunamadı. Tırnakları ve satır biçimini kontrol et.") from None
        if not rows:
            raise ValueError("Başlık satırı ve veri içeren bir CSV gir.")
        headers = [value.strip() for value in rows[0]]
        if any(not name for name in headers) or len(set(headers)) != len(headers):
            raise ValueError("Sütun adları boş veya yinelenmiş olamaz.")
        data = rows[1:]
        malformed = [i for i, row in enumerate(data, 1) if len(row) != len(headers)]
        valid = [tuple(cell.strip() for cell in row) for row in data if len(row) == len(headers)]
        repeats = Counter(valid)
        columns = {}
        for i, name in enumerate(headers):
            values = [row[i] for row in valid if row[i]]
            frequencies = Counter(value.casefold() for value in values)
            variants = {value for value in values if frequencies[value.casefold()] > 1}
            variant_keys = Counter(value.casefold() for value in variants)
            columns[name] = {
                "bos_hucre": len(valid) - len(values),
                "farkli_dolu_deger": len(set(values)),
                "buyuk_kucuk_harf_varyanti_grubu": sum(n > 1 for n in variant_keys.values()),
            }
        report = {
            "veri_satiri": len(data),
            "gecerli_satir": len(valid),
            "sutun_sayisi_farkli_satir": len(malformed),
            "sutun_sayisi_farkli_kayit_numaralari": malformed[:15],
            "tekrar_satiri": sum(count - 1 for count in repeats.values()),
            "sutunlar": columns,
        }
        self.status = f"{len(data)} veri satırı incelendi."
        return Message(text=json.dumps(report, ensure_ascii=False))

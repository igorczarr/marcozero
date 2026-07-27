import io
import csv
from typing import List, Dict, Any

class ExcelManager:
    """
    Gerenciador de Exportação de Relatórios e Matrizes Táticas para CSV/Excel.
    """

    @staticmethod
    def export_to_csv_bytes(data: List[Dict[str, Any]]) -> bytes:
        """Exporta uma lista de dicionários para um buffer de bytes CSV em UTF-8 (com BOM para o Excel)."""
        if not data:
            return b""

        output = io.StringIO()
        # Adiciona UTF-8 BOM para garantir acentuação correta no Microsoft Excel
        output.write('\ufeff')
        
        headers = list(data[0].keys())
        writer = csv.DictWriter(output, fieldnames=headers)
        writer.writeheader()
        writer.writerows(data)

        return output.getvalue().encode('utf-8')

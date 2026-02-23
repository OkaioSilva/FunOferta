# import re
# from typing import List, Dict

# URL_REGEX = re.compile(r'http[s]?://\S+')

# def extract_links(text: str):
#     return URL_REGEX.findall(text)

# def parse_product_info(text: str) -> Dict:
#     lines = [l.strip() for l in text.splitlines() if l.strip()]
#     name = lines[0] if lines else "Produto sem nome"

#     price_match = re.search(r'R\$\s*\d+[\.,]\d{2}', text)
#     price = price_match.group(0) if price_match else None

#     return {
#         "name": name,
#         "price_text": price,
#     }


# def filter_offer_messages(messages: List[Dict]):
#     offers = []
#     for msg in messages:
#         text = msg["text"]
#         links = extract_links(text)
#         if not links:
#             continue

#         info = parse_product_info(text)
#         offers.append({
#             "channel": msg["channel"],
#             "id": msg["id"],
#             "text": text,
#             "links": links,
#             "product_name": info["name"],
#             "price_text": info["price_text"],
#             "raw": msg["raw"],
#         })

#         return offers

import re
from typing import List, Dict

# Regex melhorada para links
URL_REGEX = re.compile(r'https?://\S+')

# Regex para preços mais robusta
# Aceita: R$ 2,19 | R$ 2.199,90 | R$ 2.199.999,90 (com sepadores de milhar)
PRICE_REGEX = re.compile(
    r'R\$\s*\d+(?:[.,]\d{3})*[.,]\d{2}|'  # R$ 2.199,90 ou R$ 2,19 com separadores de milhar
    r'R\$ \d+,\d{2}|'
    r'\d+,\d{2}\s*R\$|'
    r'por\s*R\$\s*\d+(?:[.,]\d{3})*[.,]\d{2}',  # "por R$ 2.199,90"
    re.IGNORECASE
)

def extract_links(text: str) -> List[str]:
    """Extrai todos os links do texto."""
    return URL_REGEX.findall(text)

def parse_product_info(text: str) -> Dict:
    """Extrai nome e preço do texto da mensagem."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    name = lines[0] if lines else "Produto sem nome"

    price_match = PRICE_REGEX.search(text)
    price = None
    if price_match:
        raw_price = price_match.group(0)

        # Extrair parte numérica (aceita separadores de milhar '.' ou ',' e separador decimal '.' ou ',')
        m = re.search(r"\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?", raw_price)
        if m:
            num_str = m.group(0)
            # Normalizar para float: remover separadores de milhar e usar '.' como decimal
            if ',' in num_str and '.' in num_str:
                # Ex: '2.199,90' -> remove dots, replace comma with dot
                norm = num_str.replace('.', '').replace(',', '.')
            else:
                # Se só tem vírgula, vírgula é decimal; se só tem ponto, ponto é decimal
                norm = num_str.replace(',', '.')

            try:
                value = float(norm)
                # Formatar de volta para padrão BRL: milhares com '.' e decimais com ','
                integer = int(value)
                cents = int(round((value - integer) * 100))
                # Ajuste caso rounding gere 100
                if cents == 100:
                    integer += 1
                    cents = 0

                # Formatar milhares manualmente
                int_s = str(integer)
                parts = []
                while int_s:
                    parts.append(int_s[-3:])
                    int_s = int_s[:-3]
                integer_with_sep = '.'.join(reversed(parts))

                price = f"R$ {integer_with_sep},{cents:02d}"
            except Exception:
                price = raw_price.strip()
        else:
            price = raw_price.strip()

    return {
        "name": name,
        "price_text": price,
    }

def filter_offer_messages(messages: List[Dict]) -> List[Dict]:
    """
    Filtra mensagens que têm links.
    Prioriza o primeiro link (geralmente o principal).
    """
    offers = []

    for msg in messages:
        text = msg["text"]
        links = extract_links(text)

        if not links:
            continue

        info = parse_product_info(text)

        offers.append({
            "channel": msg["channel"],
            "id": msg["id"],
            "text": text,
            "links": links,
            "main_link": links[0],  # primeiro link é o principal
            "product_name": info["name"],
            "price_text": info["price_text"],
            "raw": msg["raw"],
            "media_path": msg.get("media_path"),  # da reader.py
        })

    return offers
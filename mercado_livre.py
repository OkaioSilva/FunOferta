import re
from urllib.parse import urlparse
from typing import Optional, Dict

import requests

# Regex para pegar algo tipo /MLB123456789 na URL
ITEM_ID_REGEX = re.compile(r'/ML[B|A]\d+', re.IGNORECASE)


def is_mercadolivre_url(url: str) -> bool:
    host = urlparse(url).netloc.lower()
    return "mercadolivre.com" in host or "mercadolibre.com" in host


def resolve_final_url(short_url: str, timeout: int = 10) -> str:
    """
    Resolve redirects de um link encurtado e retorna a URL final.
    Se der erro, retorna a URL original.
    """
    try:
        resp = requests.get(short_url, allow_redirects=True, timeout=timeout)
        resp.raise_for_status()
        return resp.url
    except Exception as e:
        print(f"⚠️ Erro ao resolver URL {short_url}: {e}")
        return short_url


def extract_item_id_from_url(url: str) -> Optional[str]:
    """
    Tenta extrair o item_id (MLB...) da URL final.
    Ex.: https://produto.mercadolivre.com.br/MLB123456789-nome...
    """
    parsed = urlparse(url)
    path = parsed.path.upper()  # facilita regex

    m = ITEM_ID_REGEX.search(path)
    if m:
        # m.group(0) é algo tipo "/MLB123456789"
        item_id = m.group(0).lstrip("/")
        return item_id

    return None


def get_ml_item_details(item_id: str) -> Optional[Dict]:
    """
    Consulta a API pública do Mercado Livre para pegar detalhes do produto.
    Exemplo de endpoint: https://api.mercadolibre.com/items/MLB474720094 [web:69][web:72]
    """
    url = f"https://api.mercadolibre.com/items/{item_id}"

    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        # Campos principais que nos interessam
        title = data.get("title")
        price = data.get("price")
        currency_id = data.get("currency_id")
        permalink = data.get("permalink")
        pictures = data.get("pictures") or []
        thumbnail = data.get("thumbnail")

        first_image = None
        if pictures:
            first_image = pictures[0].get("url")
        elif thumbnail:
            first_image = thumbnail

        return {
            "item_id": item_id,
            "title": title,
            "price": price,
            "currency_id": currency_id,
            "permalink": permalink,
            "image_url": first_image,
            "raw": data,
        }

    except Exception as e:
        print(f"⚠️ Erro ao buscar detalhes do item {item_id}: {e}")
        return None


def enrich_offer_with_ml_data(offer: Dict) -> Dict:
    main_link = offer.get("main_link")
    if not main_link:
        return offer

    # 1) Resolver redirects
    final_url = resolve_final_url(main_link)
    offer["ml_final_url"] = final_url

    if not is_mercadolivre_url(final_url):
        # Não é link do Mercado Livre -> deixa como está
        return offer

    # 2) Extrair item_id
    item_id = extract_item_id_from_url(final_url)
    if not item_id:
        print(f"⚠️ Não foi possível extrair item_id da URL: {final_url}")
        return offer

    offer["ml_item_id"] = item_id

    # 3) Buscar detalhes do item
    details = get_ml_item_details(item_id)
    if not details:
        return offer

    # 4) Enriquecer dados
    # Se o título do ML for melhor, substitui.
    if details.get("title"):
        offer["product_name"] = details["title"]

    # Se tiver preço na API, formata em texto
    if details.get("price") is not None:
        # Simples: "R$ 123.45" (você pode formatar melhor depois)
        currency = details.get("currency_id", "BRL")
        if currency == "BRL":
            offer["price_text"] = f"R$ {details['price']:.2f}".replace(".", ",")
        else:
            offer["price_text"] = f"{details['price']} {currency}"

    # Link bruto definitivo (permalink oficial do ML)
    if details.get("permalink"):
        offer["ml_permalink"] = details["permalink"]
    else:
        offer["ml_permalink"] = final_url

    # Imagem principal (URL) – você pode baixar depois se quiser
    offer["ml_image_url"] = details.get("image_url")

    return offer

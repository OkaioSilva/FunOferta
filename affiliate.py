# def generate_affiliate_link(original_link: str) -> str:
#     """
#     Placeholder: você precisa adaptar isso para a lógica dos programas de afiliado
#     que você realmente usa (Amazon, ML, Shopee).
#     """
#     # Exemplo fictício:
#     # - se o link é da Amazon, adiciona ?tag=seu_codigo
#     # - se é Mercado Livre, talvez use outro padrão.
#     if "amazon.com" in original_link:
#         sep = "&" if "?" in original_link else "?"
#         return f"{original_link}{sep}tag=SEU_ID_AFILIADO"
#     elif "mercadolivre.com" in original_link:
#         # lógica fictícia
#         return original_link
#     elif "shopee" in original_link:
#         # lógica fictícia
#         return original_link
#     else:
#         # se não reconhece, retorna o link original
#         return original_link

from urllib.parse import urlparse

def is_mercadolivre_affiliate(url: str) -> bool:
    """Detecta se é link de afiliado do Mercado Livre (/sec/)."""
    parsed = urlparse(url)
    path = parsed.path.lower()
    return path.startswith("/sec/")

def is_amazon_affiliate(url: str) -> bool:
    """Detecta tag de afiliado da Amazon."""
    parsed = urlparse(url)
    return "tag=" in parsed.query

def classify_link(url: str) -> dict:
    """
    Classifica o tipo de link (para log/analytics).
    """
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    
    result = {
        "domain": host,
        "is_ml": "mercadolivre.com" in host or "mercadolibre.com" in host,
        "is_ml_affiliate": False,
        "is_amazon_affiliate": False,
        "is_shopee": "shopee" in host,
    }
    
    if result["is_ml"]:
        result["is_ml_affiliate"] = is_mercadolivre_affiliate(url)
    
    if "amazon" in host:
        result["is_amazon_affiliate"] = is_amazon_affiliate(url)
    
    return result

def generate_affiliate_link(original_link: str) -> str:
    """
    NA NOVA ARQUITETURA: não gera links afiliados automaticamente.
    Você vai fornecer no grupo privado.
    Mas mantém a função para compatibilidade futura.
    """
    # Log para você ver que tipo de link chegou
    classification = classify_link(original_link)
    print(f"🔍 Link classificado: {classification}")
    
    return original_link  # devolve o original
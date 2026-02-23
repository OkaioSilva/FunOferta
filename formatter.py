import re
import random
from typing import Optional


def expand_short_link(url: str) -> str:
    """
    Expande links curtos de Mercado Livre.
    Se for um link curto como 'https://mercadolivre.com/sec/2Fmsmr9',
    tenta extrair e retornar um link mais completo.
    Se não conseguir, retorna o original.
    """
    # Se já é um link completo do tipo .com.br/...#..., retorna como está
    if "position=" in url or "tracking_id=" in url:
        return url
    
    # Link curto típico: https://mercadolivre.com/sec/CODIGO
    # Tenta melhorar, mas por enquanto retorna como está
    # (Mercado Livre redireciona automaticamente)
    return url


def build_work_offer_message(product_name: str, price_text: str, ml_link: str, source_channel: str) -> str:
    """
    Mensagem para o grupo privado de trabalho.
    Inclui link bruto + instruções claras.
    """
    parts = []
    parts.append("🛒 **NOVA OFERTA PARA APROVAR** 🛒")
    parts.append(f"🔥 **Produto:** {product_name}")
    
    if price_text:
        parts.append(f"💰 **Preço:** {price_text}")
    
    parts.append(f"📢 **Canal origem:** {source_channel}")
    parts.append("")
    parts.append(f"🔗 **LINK BRUTO ML:** {ml_link}")
    parts.append("")
    parts.append("👇 **INSTRUÇÕES:**")
    parts.append("1️⃣ Clique no link acima")
    parts.append("2️⃣ Abra no Mercado Livre")
    parts.append("3️⃣ Gere SEU link de afiliado")
    parts.append("4️⃣ **RESPONDA esta mensagem colando só o SEU LINK**")
    
    return "\n".join(parts)


def _generate_chamativa(product_name: str, price_text: Optional[str] = None, coupon: Optional[str] = None) -> str:
    """Gera uma frase chamativa curta e alinhada ao produto.
    Usa templates simples com seleção por palavra-chave e aleatoriedade.
    """
    templates_general = [
        "Imperdível: {name} {price} — só por tempo limitado!",
        "Corra! {name} por {price} — estoque limitado.",
        "Oferta relâmpago: {name} — não perca essa chance!",
        "Promoção quente: {name} {price} — aproveite já!",
        "Achamos esse preço para {name} — garanta antes que acabe!",
    ]

    templates_electronics = [
        "Preço absurdo em {name} — perfeito pra quem quer performance!",
        "Top oferta em {name} — entrega rápida e preço baixo.",
        "{name} com desconto sensacional — corre pro link!",
    ]

    name_low = (product_name or "").lower()
    chosen = templates_general
    # Palavras-chave simples para escolher tom
    if any(k in name_low for k in ("tv", "smart tv", "tcl", "samsung", 'oled')):
        chosen = templates_electronics
    elif any(k in name_low for k in ("iphone", "galaxy", "celular", "smartphone", "moto", "xiaomi")):
        chosen = templates_electronics
    elif any(k in name_low for k in ("notebook", "laptop", "rog", "asus", "lenovo")):
        chosen = templates_electronics

    tpl = random.choice(chosen)
    price_part = f"por {price_text}" if price_text else ""
    coupon_part = f" (cupom: {coupon})" if coupon else ""
    # Preenche template
    try:
        return tpl.format(name=product_name, price=price_part, coupon=coupon_part)
    except Exception:
        # Fallback simples
        base = f"{product_name} {price_part}".strip()
        return f"Oferta: {base}{coupon_part}".strip()


def build_final_offer_message(product_name: str, price_text: Optional[str], affiliate_link: str, coupon: Optional[str] = None, excerpt: Optional[str] = None) -> str:
    """
    Monta a mensagem final para o canal principal usando campos estruturados.
    Envia APENAS o link de afiliado (remove link original).

    Campos:
      - product_name: título do produto
      - price_text: texto do preço (ex.: "R$ 1.299")
      - affiliate_link: link de afiliado final (obrigatório)
      - coupon: código do cupom, se houver
      - excerpt: pequeno trecho/descritivo adicional (opcional)
    """
    parts = []

    # Frase chamativa dinâmica
    chamativa = _generate_chamativa(product_name or "Oferta", price_text, coupon)
    parts.append(chamativa)

    # Informação do produto
    if product_name:
        parts.append(f"🛒 {product_name}")

    if price_text:
        parts.append(f"💰 {price_text}")

    if coupon:
        parts.append(f"🏷️ Cupom: {coupon}")

    if excerpt:
        parts.append("")
        parts.append(excerpt)

    # Espaço e link de afiliado (único link)
    parts.append("")
    parts.append(f"🔗 {affiliate_link}")

    return "\n".join(parts)
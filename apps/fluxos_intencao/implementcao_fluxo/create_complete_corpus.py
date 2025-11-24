#!/usr/bin/env python3
"""
Processador completo de corpus RAG com políticas, FAQs e produtos
Cria corpus inteligente que diferencia tipos de documento
"""

import json
import re
import os

def extract_policy_data():
    """Extrai dados das políticas em formato estruturado"""
    policies = []
    
    # Política de Pagamento
    policies.append({
        "id": "payment_policy_complete",
        "title": "Política de Pagamento Curadobia",
        "content": """POLÍTICA DE PAGAMENTO

O Curadobia aceita as seguintes formas de pagamento:

• CARTÕES DE CRÉDITO: Visa, MasterCard, Elo, American Express
• BOLETO BANCÁRIO: Pagamento via boleto bancário
• PIX: Transferência instantânea PIX

PARCELAMENTO:
- Suas compras podem ser parceladas em até 4x no cartão de crédito
- Parcela mínima de R$ 50,00
- Sem juros para parcelamento em até 4x

SEGURANÇA:
- Sistema com criptografia SSL para proteção de dados
- Todas as informações são codificadas e protegidas
- Verifique o 'https' na URL durante a compra
- Dados não podem ser lidos por terceiros""",
        "type": "policy/payment",
        "metadata": {
            "source": "politicas_oficiais",
            "doc_type": "payment_policy",
            "language": "pt-BR",
            "topics": ["pagamento", "cartão", "boleto", "pix", "parcelamento", "segurança"]
        }
    })
    
    # Política de Envio
    policies.append({
        "id": "shipping_policy_complete", 
        "title": "Política de Envio e Entrega",
        "content": """POLÍTICA DE ENVIO E ENTREGA

PRAZO DE ENVIO:
- Os envios são realizados pelas Marcas Parceiras
- Prazo: até 5 dias corridos após confirmação do pagamento
- Código de rastreio disponível em até 24h após o envio

ENTREGA:
- O prazo de entrega varia conforme localidade e tipo de frete
- Entregamos para todo o Brasil
- Quando um pedido contém produtos de marcas diferentes, os itens podem ser entregues separadamente
- Cada marca tem seu próprio prazo de processamento

RASTREAMENTO:
- Código de rastreio será enviado por email
- Acompanhe o status pelos Correios
- Notificações automáticas sobre o status da entrega""",
        "type": "policy/shipping",
        "metadata": {
            "source": "politicas_oficiais",
            "doc_type": "shipping_policy", 
            "language": "pt-BR",
            "topics": ["envio", "entrega", "frete", "prazo", "rastreamento", "brasil"]
        }
    })
    
    # Política de Troca e Devolução
    policies.append({
        "id": "exchange_policy_complete",
        "title": "Política de Troca e Devolução",
        "content": """POLÍTICA DE TROCA E DEVOLUÇÃO

DIREITO DE ARREPENDIMENTO:
- Prazo: 7 dias corridos após recebimento do produto
- Garantido pelo Código de Defesa do Consumidor
- Produto deve estar em perfeitas condições

COMO SOLICITAR DEVOLUÇÃO:
1. Entre em contato pelo email: sac.curadobia@gmail.com
2. Prazo de resposta: até 2 dias úteis
3. A Marca Parceira fornecerá orientações sobre o envio
4. O Curadobia acompanha todo o processo

CONDIÇÕES PARA TROCA/DEVOLUÇÃO:
- Produto sem uso e com etiquetas originais
- Embalagem original preservada
- Nota fiscal ou comprovante de compra
- Dentro do prazo de 7 dias corridos

DEFEITOS DE FABRICAÇÃO:
- Garantia adicional conforme legislação
- Análise técnica pela marca fabricante
- Reposição ou reembolso conforme o caso""",
        "type": "policy/exchange",
        "metadata": {
            "source": "politicas_oficiais",
            "doc_type": "exchange_policy",
            "language": "pt-BR", 
            "topics": ["troca", "devolução", "arrependimento", "defeito", "garantia", "prazo"]
        }
    })
    
    # Política de Privacidade
    policies.append({
        "id": "privacy_policy_complete",
        "title": "Política de Privacidade e Proteção de Dados",
        "content": """POLÍTICA DE PRIVACIDADE

PROTEÇÃO DE DADOS:
- Cumprimos a Lei Geral de Proteção de Dados (LGPD)
- Seus dados pessoais são tratados com máxima segurança
- Não compartilhamos informações com terceiros sem autorização

DADOS COLETADOS:
- Nome, email, telefone para contato
- Endereço para entrega dos produtos
- Dados de pagamento (criptografados)
- Histórico de compras para melhor atendimento

USO DOS DADOS:
- Processar pedidos e entregas
- Comunicação sobre status dos pedidos
- Atendimento ao cliente e suporte
- Melhorias no serviço e experiência

SEUS DIREITOS:
- Acessar seus dados pessoais
- Corrigir informações incorretas
- Solicitar exclusão dos dados
- Portabilidade para outros serviços""",
        "type": "policy/privacy",
        "metadata": {
            "source": "politicas_oficiais",
            "doc_type": "privacy_policy",
            "language": "pt-BR",
            "topics": ["privacidade", "lgpd", "dados", "segurança", "direitos"]
        }
    })
    
    return policies

def load_faqs():
    """Carrega FAQs do arquivo existente"""
    faqs = []
    try:
        with open("app/retrievel/rag_data/curadobia_faqs.jsonl", "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    faq = json.loads(line)
                    # Reformata para padrão consistente
                    formatted_faq = {
                        "id": faq["id"],
                        "title": f"FAQ: {faq['id'].replace('-', ' ').title()}",
                        "content": faq["text"],
                        "type": "faq/general",
                        "metadata": faq["metadata"]
                    }
                    faqs.append(formatted_faq)
    except Exception as e:
        print(f"❌ Erro ao carregar FAQs: {e}")
    
    return faqs

def load_extra_policies():
    """Carrega políticas extras do arquivo JSON"""
    extras = []
    try:
        with open("app/retrievel/rag_data/politicas_extra.json", "r", encoding="utf-8") as f:
            policies_data = json.load(f)
            
            for policy in policies_data:
                formatted_policy = {
                    "id": policy["id"],
                    "title": f"Política: {policy['id'].replace('-', ' ').title()}",
                    "content": policy["text"],
                    "type": f"policy/{policy['metadata']['doc_type']}",
                    "metadata": policy["metadata"]
                }
                extras.append(formatted_policy)
    except Exception as e:
        print(f"❌ Erro ao carregar políticas extras: {e}")
    
    return extras

def load_products():
    """Carrega produtos do corpus existente"""
    products = []
    try:
        with open("rag_corpus_curadobia_todos_produtos.jsonl", "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    product = json.loads(line)
                    # Reformata para padrão consistente
                    formatted_product = {
                        "id": product.get("id", "unknown"),
                        "title": product.get("title", "Produto"),
                        "content": product.get("content", ""),
                        "type": "catalog/product",
                        "metadata": product.get("metadata", {})
                    }
                    products.append(formatted_product)
    except Exception as e:
        print(f"❌ Erro ao carregar produtos: {e}")
    
    return products

def add_support_info():
    """Adiciona informações de suporte e atendimento"""
    support_docs = []
    
    # Informações de Contato
    support_docs.append({
        "id": "contact_info_complete",
        "title": "Informações de Contato e Atendimento",
        "content": """ATENDIMENTO AO CLIENTE

CANAIS DE CONTATO:
• WhatsApp: (11) 97231-7025
• Email: sac.curadobia@gmail.com
• Horário de atendimento: Segunda a Sexta, 9h às 18h

TIPOS DE ATENDIMENTO:
- Dúvidas sobre produtos e marcas
- Suporte com pedidos e entregas
- Solicitações de troca e devolução
- Consultoria de moda e styling
- Personal shopper

TEMPO DE RESPOSTA:
- WhatsApp: Imediato durante horário comercial
- Email: Até 2 dias úteis
- Solicitações de devolução: Até 2 dias úteis

SOBRE O CURADOBIA:
- Marketplace de moda feminina
- Operado pela Roupa de Padoca LTDA
- CNPJ: 47.481.520/0001-27
- Atua como intermediário entre marcas e consumidores""",
        "type": "support/contact",
        "metadata": {
            "source": "contato_oficial",
            "doc_type": "contact_info",
            "language": "pt-BR",
            "topics": ["contato", "whatsapp", "email", "atendimento", "suporte"]
        }
    })
    
    # Informações sobre Tecidos
    support_docs.append({
        "id": "fabric_care_guide",
        "title": "Guia de Tecidos e Cuidados",
        "content": """GUIA DE TECIDOS E CUIDADOS

TIPOS DE TECIDOS UTILIZADOS:
• Algodão: Confortável, respirável, ideal para o dia a dia
• Jersey: Macio, com elasticidade, perfeito para blusas e vestidos
• Tricot: Textura única, elegante, versátil para diferentes ocasiões
• Neoprene: Estruturado, moderno, mantém o formato das peças
• Emana: Tecnológico, com propriedades cosméticas
• Kanvas: Resistente, durável, ideal para peças estruturadas

CUIDADOS COM AS PEÇAS:
- Sempre verifique a etiqueta de cuidados
- Lave à máquina em temperatura adequada
- Use sabão neutro para tecidos delicados
- Evite torcer peças de tricot e jersey
- Seque à sombra para preservar as cores
- Passe com temperatura baixa em tecidos sintéticos

TECIDOS PARA CADA ESTAÇÃO:
• Verão: Algodão, jersey leve, tecidos respiráveis
• Inverno: Tricot, malhas mais densas, tecidos que aquecem
• Meia-estação: Tecidos versáteis, camadas leves

SUSTENTABILIDADE:
- Priorizamos marcas com práticas sustentáveis
- Tecidos de algodão orgânico quando disponível
- Processo de tingimento ecológico""",
        "type": "guide/fabric",
        "metadata": {
            "source": "guia_produtos",
            "doc_type": "fabric_guide",
            "language": "pt-BR",
            "topics": ["tecidos", "cuidados", "algodão", "jersey", "tricot", "sustentabilidade"]
        }
    })
    
    return support_docs

def create_complete_corpus():
    """Cria corpus completo com todos os tipos de documento"""
    print("🔧 CRIANDO CORPUS RAG COMPLETO...")
    print("="*50)
    
    # Carrega todos os tipos de documento
    print("📄 Extraindo políticas principais...")
    policies = extract_policy_data()
    print(f"   ✅ {len(policies)} políticas extraídas")
    
    print("❓ Carregando FAQs...")
    faqs = load_faqs()
    print(f"   ✅ {len(faqs)} FAQs carregados")
    
    print("📋 Carregando políticas extras...")
    extras = load_extra_policies()
    print(f"   ✅ {len(extras)} políticas extras carregadas")
    
    print("🛍️ Carregando produtos...")
    products = load_products()
    print(f"   ✅ {len(products)} produtos carregados")
    
    print("🆘 Adicionando informações de suporte...")
    support = add_support_info()
    print(f"   ✅ {len(support)} documentos de suporte adicionados")
    
    # Combina todos os documentos
    all_documents = policies + faqs + extras + products + support
    
    print(f"\n📊 RESUMO DO CORPUS:")
    print(f"   • Total de documentos: {len(all_documents)}")
    
    # Conta por tipo
    types_count = {}
    for doc in all_documents:
        doc_type = doc["type"]
        types_count[doc_type] = types_count.get(doc_type, 0) + 1
    
    print(f"   • Tipos de documento:")
    for doc_type, count in types_count.items():
        print(f"     - {doc_type}: {count}")
    
    # Salva corpus completo
    corpus_file = "rag_corpus_curadobia_completo.jsonl"
    with open(corpus_file, "w", encoding="utf-8") as f:
        for doc in all_documents:
            json.dump(doc, f, ensure_ascii=False)
            f.write("\n")
    
    print(f"\n✅ Corpus salvo em: {corpus_file}")
    return all_documents, corpus_file

if __name__ == "__main__":
    docs, filename = create_complete_corpus()
    print(f"\n🎯 CORPUS COMPLETO CRIADO COM SUCESSO!")
    print(f"   📁 Arquivo: {filename}")
    print(f"   📊 Total: {len(docs)} documentos")
    print(f"\n🚀 Agora o RAG terá informações completas sobre:")
    print(f"   • Políticas de pagamento, envio e troca")
    print(f"   • FAQs sobre funcionamento")
    print(f"   • Informações de contato e suporte")
    print(f"   • Guias sobre tecidos e cuidados")
    print(f"   • Catálogo completo de produtos")
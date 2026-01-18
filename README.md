# 💰 API Cotação Dólar BCB

API FastAPI para consulta de cotações do dólar americano através do Banco Central do Brasil (BCB).

## 🚀 Funcionalidades

- Consulta cotação atual (último dia útil)
- Consulta cotação por data específica
- Interface web para consultas
- Tratamento automático de feriados e fins de semana
- Integração com BrasilAPI para feriados nacionais

## 📋 Endpoints

### GET `/`
Interface web para consultas interativas

### GET `/cotacao`
Retorna a cotação do último dia útil disponível

**Resposta:**
```json
{
  "cotacaoCompra": 5.1234,
  "cotacaoVenda": 5.1240,
  "data": "15/12/2023",
  "hora": "13:30:00"
}
```

### GET `/cotacao/{data}`
Retorna a cotação de uma data específica (formato: YYYY-MM-DD)

**Exemplo:** `/cotacao/2023-12-15`

## 🛠️ Instalação

1. Clone o repositório:
```bash
git clone https://github.com/dsantosinfo/get_dolar_bcb.git
cd get_dolar_bcb
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Execute a aplicação:
```bash
uvicorn api:app --reload
```

4. Acesse: http://localhost:8000

## 📦 Dependências

- FastAPI 0.104.1
- Uvicorn 0.24.0
- Requests 2.31.0
- Jinja2 3.1.2

## 🔧 Como Funciona

A API consulta automaticamente:
1. **Feriados nacionais** via BrasilAPI
2. **Fins de semana** (sábados e domingos)
3. **Último dia útil** disponível no BCB

Quando uma data cai em feriado ou fim de semana, a API retrocede automaticamente até encontrar um dia útil com dados disponíveis.

## 📊 Fonte dos Dados

- **Cotações:** Banco Central do Brasil (BCB) - Sistema PTAX
- **Feriados:** BrasilAPI

## 👨‍💻 Desenvolvedor

**DSantos Info**  
🌐 https://dsantosinfo.com.br/

## 📄 Licença

Este projeto está sob a licença MIT.
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from datetime import datetime, timedelta
import requests

app = FastAPI(title="API Cotação Dólar BCB")
templates = Jinja2Templates(directory="templates")

def get_holidays(year):
    """Busca feriados via BrasilAPI"""
    try:
        response = requests.get(f"https://brasilapi.com.br/api/feriados/v1/{year}", timeout=10)
        response.raise_for_status()
        return {item['date'] for item in response.json()}
    except:
        return set()

def get_business_day_from_date(input_date):
    """Encontra dia útil retrocedendo da data informada (padrão n8n)"""
    date_obj = input_date
    holidays = get_holidays(date_obj.year)
    
    while True:
        weekday = date_obj.weekday()  # 0=segunda, 6=domingo
        is_weekend = weekday >= 5  # sábado ou domingo
        date_str = date_obj.strftime('%Y-%m-%d')
        is_holiday = date_str in holidays
        
        if not is_weekend and not is_holiday:
            return date_obj
        
        date_obj -= timedelta(days=1)
        # Recarrega feriados se mudou de ano
        if date_obj.year != input_date.year:
            holidays = get_holidays(date_obj.year)

def get_bcb_cotacao(target_date):
    """Consulta BCB (padrão n8n)"""
    bcb_date = target_date.strftime('%m-%d-%Y')
    url = f"https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarDia(dataCotacao=@dataCotacao)?@dataCotacao='{bcb_date}'&$format=json"
    
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()
    
    if not data.get('value'):
        raise HTTPException(status_code=404, detail=f"Dados não encontrados para {bcb_date}")
    
    item = data['value'][0]
    raw_date = item['dataHoraCotacao'].replace(' ', 'T')
    date_obj = datetime.fromisoformat(raw_date.replace('Z', '+00:00') if raw_date.endswith('Z') else raw_date)
    
    return {
        "cotacaoCompra": item['cotacaoCompra'],
        "cotacaoVenda": item['cotacaoVenda'],
        "data": date_obj.strftime('%d/%m/%Y'),
        "hora": date_obj.strftime('%H:%M:%S')
    }

@app.get("/cotacao")
def get_cotacao_atual():
    """Cotação do dia útil (hoje - 1 dia, padrão n8n)"""
    try:
        yesterday = datetime.now() - timedelta(days=1)
        business_day = get_business_day_from_date(yesterday)
        return get_bcb_cotacao(business_day)
    except requests.exceptions.RequestException:
        raise HTTPException(status_code=503, detail="Erro ao consultar BCB")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/cotacao/{data}")
def get_cotacao_por_data(data: str):
    """Cotação por data específica"""
    try:
        input_date = datetime.strptime(data, '%Y-%m-%d')
        business_day = get_business_day_from_date(input_date)
        return get_bcb_cotacao(business_day)
    except ValueError:
        raise HTTPException(status_code=400, detail="Formato inválido. Use YYYY-MM-DD")
    except requests.exceptions.RequestException:
        raise HTTPException(status_code=503, detail="Erro ao consultar BCB")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    """Página principal para consultas"""
    return templates.TemplateResponse("index.html", {"request": request})
import json
import requests

API_KEY_TICKETMASTER = "S8OwfYj0Uu30bLukNhDmGpyur6EhPUY6"


def buscar_eventos_sp(limite=50):
    """
    Busca eventos em São Paulo garantindo captura via stateCode='SP'
    e nome de cidade compatível com a base internacional.
    """
    url = "https://app.ticketmaster.com/discovery/v2/events.json"

    # Busca abrangente cobrindo o estado de SP e ordenando por data
    params = {
        "apikey": API_KEY_TICKETMASTER,
        "countryCode": "BR",
        "stateCode": "SP",
        "size": limite,
        "sort": "date,asc",
    }

    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    }

    try:
        response = requests.get(
            url, params=params, headers=headers, timeout=10
        )
        response.raise_for_status()
        dados = response.json()

        events_data = dados.get("_embedded", {}).get("events", [])
        eventos_coletados = []

        for ev in events_data:
            nome = ev.get("name")
            link = ev.get("url")

            # Datas e Horários
            dates_info = ev.get("dates", {}).get("start", {})
            data_local = dates_info.get("localDate", "Data não informada")
            hora_local = dates_info.get("localTime", "Horário não informado")

            # Extração de Local e Coordenadas
            venues = ev.get("_embedded", {}).get("venues", [])
            local_nome = "Local não informado"
            cidade = "São Paulo"
            endereco = "Endereço não informado"
            lat, lng = None, None

            if venues:
                v = venues[0]
                local_nome = v.get("name", local_nome)
                cidade = v.get("city", {}).get("name", "São Paulo")
                rua = v.get("address", {}).get("line1", "")
                endereco = (
                    f"{rua}, {cidade} - SP" if rua else f"{cidade} - SP"
                )

                location = v.get("location", {})
                lat = location.get("latitude")
                lng = location.get("longitude")

            # Garante que focamos em São Paulo ou região metropolitana
            eventos_coletados.append({
                "id": ev.get("id"),
                "titulo": nome,
                "data": data_local,
                "horario": hora_local[:5]
                if len(hora_local) >= 5
                else hora_local,
                "local": local_nome,
                "cidade": cidade,
                "endereco": endereco,
                "coordenadas": {
                    "latitude": float(lat) if lat else None,
                    "longitude": float(lng) if lng else None,
                },
                "link": link,
            })

        print(
            f"{len(eventos_coletados)} eventos encontrados em São Paulo/SP via Ticketmaster.\n"
        )
        return eventos_coletados

    except requests.exceptions.RequestException as e:
        print(f"Erro na requisição para a Ticketmaster: {e}")
        return []


if __name__ == "__main__":
    eventos = buscar_eventos_sp(limite=30)
    print(json.dumps(eventos, indent=2, ensure_ascii=False))

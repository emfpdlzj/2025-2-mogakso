# 정리노트

### 가상환경 venv
 Venv
```zsh
source .venv/bin/activate
```

### 패키지 관리자 poetry

pip보다 현업에서 많이사용
```zsh
pip install poetry
poetry init
poetry install
```

### 웹 애플리케이션 서버
- Starlette
- FastAPI

starlette + pyndatic = fastapi

uvicorn: ASGI 서버 구현체 

### DB
- ERD
entity, attribute, relationship, Primary Key, Foreign Key 

- ORM(Object-Relational-Mapping)
SQL을 직접 작성하지 않아도 객체 지향 언어 문법으로 DB와 상호작용 가능하게 해줌. 
  - **SQLAlchemy** : Python에서 사용하는 대표적인 ORM 라이브러리
  - example/db.py 참고


### Pydantic
- 파이썬의 타입 힌트를 적극 할용하여 데이터가 주어졌응ㄹ 때 해당 데이터가 기대한 형태로 잘 들어왔는지, 누락된 정보는 없는지, 형식이 올바른지 등을 손쉽게 검증해 주는 데이터 구조체 도구
- FastAPI 기본 탑재 
- example/pydantic.py 참고 


pydantic은 입력 데이터를 검증한다면 ORM은 데이ㅓㅌ를 다루는 쪽임. ->배타적이지 않으므로 같이 많이 사용함


### SQLMODEL
= SQLAlchmey + Pydantic
- example/sqlmodel1.py 참고


일시가 있는 시간대 처리
```
from pydantic import AwareDatetime 

poetry add sqlalchemy-utc
```




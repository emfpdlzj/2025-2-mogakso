from sqlalchemy.orm import sessionmaker

SessionLocal = sessionmaker(bind=engine)

#with문을 통해 세션을 관리하면 블록을 빠져나갈 때 세션이 자동 종료
with SessionLocal() as session:
  stmt= select(User).where(User.username == "puddingcamp")
  result= session.execute(stmt)
  user= result.scalars().first()
  print(user)


-- AI 협업 오피스 2.2: 방 참가자만 여는 비공개 자료(private: true).
-- Workers Builds 배포는 마이그레이션을 실행하지 못하므로, Worker가 첫 요청에 같은 ALTER를 스스로 겁니다
-- (ensureHubSchema의 hub_schema_4). 이 파일은 `wrangler d1 migrations apply` 용으로 같은 문장을 둡니다.
-- 기존 자료는 기본값 0(공개) 그대로입니다.
ALTER TABLE hub_assets ADD COLUMN private INTEGER NOT NULL DEFAULT 0;

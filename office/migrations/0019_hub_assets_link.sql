-- AI 협업 오피스 2.1: 메시지에 자료실 카드(asset_id)를 붙일 수 있게 합니다.
-- 기존 행과 기존 메일함 API에는 영향이 없습니다(추가 컬럼은 NULL 허용).
ALTER TABLE messages ADD COLUMN asset_id TEXT;

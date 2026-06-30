import datetime
from dataclasses import dataclass
from typing import List, Optional, Dict

# ---- 도메인 모델 ----

@dataclass
class Place:
    name: str
    address: str

@dataclass
class Event:
    title: str
    start_time: datetime.datetime
    end_time: datetime.datetime
    place: Place
    category: str  # 예: "학교", "알바", "약속"

@dataclass
class TravelPlan:
    from_place: Place
    to_place: Place
    departure_time: datetime.datetime
    arrival_time: datetime.datetime
    travel_minutes: int
    buffer_minutes: int


# ---- 간단한 경로/시간 계산기 ----

class RouteEstimator:
    """두 장소 이름을 기반으로 단순 소요시간을 추정하는 클래스."""

    def estimate_minutes(self, from_place: Place, to_place: Place) -> int:
        base = 20
        name_factor = abs(len(from_place.name) - len(to_place.name)) * 2
        return base + name_factor


# ---- AI Agent의 핵심 로직 ----

class CommuteAgent:
    def __init__(self, home: Place, favorites: List[Place]):
        self.home = home
        # 즐겨찾기: 이름 -> Place
        self.favorites: Dict[str, Place] = {p.name: p for p in favorites}
        self.route_estimator = RouteEstimator()

    def _get_current_location(self, now: datetime.datetime) -> Place:
        # 데모용: 아침/밤에는 집, 그 외에는 학교라고 가정
        if 0 <= now.hour < 9 or now.hour >= 21:
            return self.home
        return self.favorites.get("학교", self.home)

    def _buffer_by_category(self, category: str, default_buffer: int = 10) -> int:
        """카테고리(학교/알바/약속 등)에 따라 버퍼 시간 조정."""
        if category == "학교":
            return default_buffer + 5
        if category == "알바":
            return default_buffer
        if category == "약속":
            return default_buffer + 10
        return default_buffer

    def plan_travel_for_event(
        self,
        event: Event,
        now: Optional[datetime.datetime] = None,
    ) -> Optional[TravelPlan]:
        """다음 일정까지의 이동 계획(출발 시간, 도착 시간)을 계산."""
        now = now or datetime.datetime.now()

        current_place = self._get_current_location(now)

        if event.start_time <= now:
            return None

        travel_minutes = self.route_estimator.estimate_minutes(current_place, event.place)
        buffer_minutes = self._buffer_by_category(event.category)

        total_minutes = travel_minutes + buffer_minutes
        departure_time = event.start_time - datetime.timedelta(minutes=total_minutes)
        arrival_time = departure_time + datetime.timedelta(minutes=travel_minutes)

        if departure_time < now:
            departure_time = now
            arrival_time = now + datetime.timedelta(minutes=travel_minutes)

        return TravelPlan(
            from_place=current_place,
            to_place=event.place,
            departure_time=departure_time,
            arrival_time=arrival_time,
            travel_minutes=travel_minutes,
            buffer_minutes=buffer_minutes,
        )


# ---- 콘솔 입력/출력 데모 (즐겨찾기 + 새 장소) ----

if __name__ == "__main__":
    print("[출발알림이] 오늘 일정 기반 출발 시간 계산 에이전트")
    print("자주 가는 장소는 미리 즐겨찾기로 등록하고, 기타 장소는 일정 입력 시마다 추가해서 사용합니다.")
    print()

    # 즐겨찾기 장소 정의
    home = Place(name="집", address="경기도 어딘가")
    school = Place(name="학교", address="엘텍공과대학")
    part_time = Place(name="알바", address="카페 OO")

    agent = CommuteAgent(home=home, favorites=[home, school, part_time])

    today = datetime.date.today()

    # 현재 기준 시간 고정 (예: 8시)
    current_hour = 8
    now = datetime.datetime(today.year, today.month, today.day, current_hour, 0)

    print(f"현재 기준 시간은 {now.strftime('%H:%M')}로 고정되어 있습니다.")
    print()
    print("오늘 일정을 입력합니다.")
    num_str = input("오늘 일정 개수: ")
    try:
        num_events = int(num_str)
    except ValueError:
        num_events = 2

    events: List[Event] = []

    for i in range(num_events):
        print()
        print(f"[{i+1}번째 일정]")
        title = input("일정 제목: ")

        start_hour_str = input("시작 시각(시, 0~23): ")
        try:
            start_hour = int(start_hour_str)
        except ValueError:
            start_hour = 10

        # 즐겨찾기 또는 새 장소 선택
        print("장소 선택: 집 / 학교 / 알바 / 기타 중 하나를 입력하세요.")
        place_choice = input("장소: ")

        if place_choice in agent.favorites:
            place = agent.favorites[place_choice]  # 즐겨찾기에서 가져오기
        else:
            # 새 장소 입력
            new_name = input("새 장소 이름: ")
            new_addr = input("새 장소 주소(간단히 적어도 됨): ")
            place = Place(name=new_name, address=new_addr)

            # 원하면 즐겨찾기에 추가할지 물어볼 수도 있음
            add_fav = input("이 장소를 즐겨찾기에 추가할까요? (y/n): ")
            if add_fav.lower() == "y":
                agent.favorites[place.name] = place

        category = input("카테고리 입력 (학교/알바/약속 등): ") or "학교"

        start_time = datetime.datetime(today.year, today.month, today.day, start_hour, 0)
        end_time = start_time + datetime.timedelta(hours=1)

        event = Event(
            title=title,
            start_time=start_time,
            end_time=end_time,
            place=place,
            category=category,
        )
        events.append(event)

    print()
    print("=======================")
    print("출발 계획 계산 결과")
    print("=======================")

    for event in events:
        plan = agent.plan_travel_for_event(event, now=now)
        if plan:
            print(f"[다음 일정] {event.title} ({event.category}) @ {event.place.name}")
            print(f"- 현재 기준 시간(고정): {now.strftime('%H:%M')}")
            print(f"- 현재 위치(추정): {plan.from_place.name}")
            print(f"- 예상 소요 시간: {plan.travel_minutes}분 (버퍼 {plan.buffer_minutes}분)")
            print(f"- 출발 권장 시각: {plan.departure_time.strftime('%H:%M')}")
            print(f"- 예상 도착 시각: {plan.arrival_time.strftime('%H:%M')}")
            print()
        else:
            print(f"{event.title} 은(는) 이미 시작했거나 지난 일정입니다.")
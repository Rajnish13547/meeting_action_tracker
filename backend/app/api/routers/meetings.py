from typing import Annotated

from fastapi import APIRouter, Query, Response, status

from app.api import mappers
from app.api.dependencies import ActingName, MeetingServiceDep
from app.core.config import API_PREFIX
from app.schemas.common import IsoDate, MeetingIdPath, error_responses
from app.schemas.meeting import MeetingCreate, MeetingDetail, MeetingList

router = APIRouter(tags=["meetings"])


@router.get(
    "/meetings",
    operation_id="listMeetings",
    summary="All meetings in a date range, for the shared calendar",
    responses=error_responses(422, 503),
)
def list_meetings(
    acting_name: ActingName,
    service: MeetingServiceDep,
    first: Annotated[IsoDate, Query(alias="from", description="First date, inclusive")],
    last: Annotated[IsoDate, Query(alias="to", description="Last date, inclusive")],
) -> MeetingList:
    return mappers.meeting_list(service.list_between(acting_name, first, last))


@router.post(
    "/meetings",
    operation_id="createMeeting",
    summary="Create a meeting; the current name becomes its creator",
    status_code=status.HTTP_201_CREATED,
    responses=error_responses(409, 422, 503),
)
def create_meeting(
    body: MeetingCreate,
    acting_name: ActingName,
    response: Response,
    service: MeetingServiceDep,
) -> MeetingDetail:
    view = service.create(acting_name, body.title, body.date, body.attendees)
    response.headers["Location"] = f"{API_PREFIX}/meetings/{view.id}"
    return mappers.meeting_detail(view)


@router.get(
    "/meetings/{meetingId}",
    operation_id="getMeeting",
    summary="Meeting details with attendees and tasks",
    responses=error_responses(404, 422, 503),
)
def get_meeting(
    meeting_id: MeetingIdPath, acting_name: ActingName, service: MeetingServiceDep
) -> MeetingDetail:
    return mappers.meeting_detail(service.get(acting_name, meeting_id))


@router.get(
    "/previous-meetings",
    operation_id="listPreviousMeetings",
    summary="Past meetings the current person attends or created",
    responses=error_responses(422, 503),
)
def list_previous_meetings(
    acting_name: ActingName,
    service: MeetingServiceDep,
    before: Annotated[
        IsoDate,
        Query(description="The viewer's local date today; only earlier meetings are returned"),
    ],
) -> MeetingList:
    return mappers.meeting_list(service.list_previous(acting_name, before))

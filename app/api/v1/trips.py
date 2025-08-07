from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from ...database import get_db
from ...models import User, Trip, TripMember
from ...schemas import (
    TripCreate, TripUpdate, TripResponse, TripListResponse,
    TripMemberCreate, TripMemberUpdate, TripMemberResponse,
    TripStatus, TripMemberRole
)
from ...utils import validate_trip_name, validate_currency_code
from ...dependencies import (
    get_current_user, get_trip_and_verify_access, 
    require_trip_admin, require_trip_owner
)

router = APIRouter()


@router.get("/", response_model=List[TripListResponse])
async def list_trips(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all trips for the current user."""
    result = await db.execute(
        select(Trip)
        .join(TripMember)
        .where(TripMember.user_id == current_user.id)
        .order_by(Trip.created_at.desc())
    )
    trips = result.scalars().all()
    return trips


@router.post("/", response_model=TripResponse)
async def create_trip(
    trip_data: TripCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new trip."""
    # Validate input
    validate_trip_name(trip_data.name)
    validate_currency_code(trip_data.currency_code)
    
    if trip_data.start_date >= trip_data.end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End date must be after start date"
        )
    
    # Create trip
    db_trip = Trip(
        name=trip_data.name,
        description=trip_data.description,
        destination=trip_data.destination,
        start_date=trip_data.start_date,
        end_date=trip_data.end_date,
        created_by=current_user.id,
        currency_code=trip_data.currency_code,
        budget=trip_data.budget
    )
    
    db.add(db_trip)
    await db.flush()  # Get the trip ID
    
    # Add creator as owner
    trip_member = TripMember(
        trip_id=db_trip.id,
        user_id=current_user.id,
        role=TripMemberRole.OWNER
    )
    
    db.add(trip_member)
    await db.commit()
    
    # Refresh and load relationships
    await db.refresh(db_trip)
    result = await db.execute(
        select(Trip)
        .options(selectinload(Trip.members).selectinload(TripMember.user))
        .where(Trip.id == db_trip.id)
    )
    trip_with_members = result.scalar_one()
    
    return trip_with_members


@router.get("/{trip_id}", response_model=TripResponse)
async def get_trip(
    trip: Trip = Depends(get_trip_and_verify_access),
    db: AsyncSession = Depends(get_db)
):
    """Get trip details."""
    # Load trip with members
    result = await db.execute(
        select(Trip)
        .options(selectinload(Trip.members).selectinload(TripMember.user))
        .where(Trip.id == trip.id)
    )
    trip_with_members = result.scalar_one()
    
    return trip_with_members


@router.put("/{trip_id}", response_model=TripResponse)
async def update_trip(
    trip_data: TripUpdate,
    trip: Trip = Depends(require_trip_admin),
    db: AsyncSession = Depends(get_db)
):
    """Update trip details (requires admin or owner role)."""
    # Validate input
    if trip_data.name is not None:
        validate_trip_name(trip_data.name)
        trip.name = trip_data.name
    
    if trip_data.currency_code is not None:
        validate_currency_code(trip_data.currency_code)
        trip.currency_code = trip_data.currency_code
    
    if trip_data.description is not None:
        trip.description = trip_data.description
    
    if trip_data.destination is not None:
        trip.destination = trip_data.destination
    
    if trip_data.start_date is not None:
        trip.start_date = trip_data.start_date
    
    if trip_data.end_date is not None:
        trip.end_date = trip_data.end_date
    
    if trip_data.budget is not None:
        trip.budget = trip_data.budget
    
    if trip_data.status is not None:
        trip.status = trip_data.status
    
    # Validate dates
    if trip.start_date >= trip.end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End date must be after start date"
        )
    
    await db.commit()
    await db.refresh(trip)
    
    # Load trip with members
    result = await db.execute(
        select(Trip)
        .options(selectinload(Trip.members).selectinload(TripMember.user))
        .where(Trip.id == trip.id)
    )
    trip_with_members = result.scalar_one()
    
    return trip_with_members


@router.delete("/{trip_id}")
async def delete_trip(
    trip: Trip = Depends(require_trip_owner),
    db: AsyncSession = Depends(get_db)
):
    """Delete trip (requires owner role)."""
    await db.delete(trip)
    await db.commit()
    return {"message": "Trip deleted successfully"}


@router.get("/{trip_id}/members", response_model=List[TripMemberResponse])
async def list_trip_members(
    trip: Trip = Depends(get_trip_and_verify_access),
    db: AsyncSession = Depends(get_db)
):
    """List trip members."""
    result = await db.execute(
        select(TripMember)
        .options(selectinload(TripMember.user))
        .where(TripMember.trip_id == trip.id)
    )
    members = result.scalars().all()
    return members


@router.post("/{trip_id}/members/invite")
async def invite_member(
    member_data: TripMemberCreate,
    trip: Trip = Depends(require_trip_admin),
    db: AsyncSession = Depends(get_db)
):
    """Invite a user to the trip (requires admin or owner role)."""
    # Check if user exists
    result = await db.execute(select(User).where(User.id == member_data.user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if user is already a member
    existing_member = await db.execute(
        select(TripMember).where(
            TripMember.trip_id == trip.id,
            TripMember.user_id == member_data.user_id
        )
    )
    
    if existing_member.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already a member of this trip"
        )
    
    # Add member
    trip_member = TripMember(
        trip_id=trip.id,
        user_id=member_data.user_id,
        role=member_data.role
    )
    
    db.add(trip_member)
    await db.commit()
    
    return {"message": "User invited successfully"}


@router.put("/{trip_id}/members/{user_id}", response_model=TripMemberResponse)
async def update_member_role(
    user_id: UUID,
    member_data: TripMemberUpdate,
    trip: Trip = Depends(require_trip_owner),
    db: AsyncSession = Depends(get_db)
):
    """Update member role (requires owner role)."""
    result = await db.execute(
        select(TripMember)
        .options(selectinload(TripMember.user))
        .where(TripMember.trip_id == trip.id, TripMember.user_id == user_id)
    )
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )
    
    # Prevent demoting the last owner
    if member.role == TripMemberRole.OWNER and member_data.role != TripMemberRole.OWNER:
        owner_count = await db.execute(
            select(TripMember).where(
                TripMember.trip_id == trip.id,
                TripMember.role == TripMemberRole.OWNER
            )
        )
        
        if len(owner_count.scalars().all()) == 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot demote the last owner of the trip"
            )
    
    member.role = member_data.role
    await db.commit()
    await db.refresh(member)
    
    return member


@router.delete("/{trip_id}/members/{user_id}")
async def remove_member(
    user_id: UUID,
    trip: Trip = Depends(require_trip_admin),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Remove member from trip (requires admin or owner role)."""
    result = await db.execute(
        select(TripMember).where(
            TripMember.trip_id == trip.id,
            TripMember.user_id == user_id
        )
    )
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )
    
    # Prevent removing the last owner
    if member.role == TripMemberRole.OWNER:
        owner_count = await db.execute(
            select(TripMember).where(
                TripMember.trip_id == trip.id,
                TripMember.role == TripMemberRole.OWNER
            )
        )
        
        if len(owner_count.scalars().all()) == 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot remove the last owner of the trip"
            )
    
    await db.delete(member)
    await db.commit()
    
    return {"message": "Member removed successfully"}
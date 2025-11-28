from enum import Enum
from typing import Callable, Dict, Tuple

# --- Domain Enums ---


class PokerState(Enum):
    HAND_START = 1
    PRE_FLOP_DEALING = 2
    PRE_FLOP_BETTING = 3
    FLOP_DEALING = 4
    FLOP_DEAL_COMPLETE = 5
    FLOP_BETTING = 6
    TURN_DEALING = 7
    TURN_DEAL_COMPLETE = 8
    TURN_BETTING = 9
    RIVER_DEALING = 10
    RIVER_DEAL_COMPLETE = 11
    RIVER_BETTING = 12
    SHOWDOWN = 13
    HAND_ABORTED = 14
    HAND_END = 15


class PokerEvent(Enum):
    START_HAND = 1
    DEALING_DONE = 2  # Used after private cards, flop, turn, and river
    BETTING_COMPLETE_CONTINUE = 3  # Betting complete, two or more players remain
    BETTING_COMPLETE_ABORT = 4  # Betting complete, only one player remains
    TRANSITION_TO_NEXT_HAND = 5  # Cleanup is done, start the next hand


# --- Actions (Side Effects / API Calls) ---
# These functions implement the system's response to a transition.


def action_post_blinds_and_deal_private():
    """Action for HAND_START -> PRE_FLOP_DEALING."""
    print("ACTION: 💰 API: Posting blinds. ♠️ API: Starting private card deal/read.")


def action_start_betting_round(round_name: str):
    """Generic action to start any betting round."""
    print(f"ACTION: 💰 API: Starting {round_name} betting round...")


def action_deal_flop():
    """Action for PRE_FLOP_BETTING -> FLOP_DEALING."""
    print(
        "ACTION: 🎴 API: Dealing 3 community cards (Flop) and activating camera read."
    )


def action_deal_turn():
    """Action for FLOP_BETTING -> TURN_DEALING."""
    print("ACTION: 🎴 API: Dealing 1 community card (Turn) and activating camera read.")


def action_deal_river():
    """Action for TURN_BETTING -> RIVER_DEALING."""
    print(
        "ACTION: 🎴 API: Dealing 1 community card (River) and activating camera read."
    )


def action_transition_to_showdown():
    """Action for RIVER_BETTING -> SHOWDOWN."""
    print(
        "ACTION: ✨ API: Final betting done. Triggering player hand reveal/read and final winner calculation."
    )


def action_award_pot_early():
    """Action for ABORT event."""
    print(
        "ACTION: 🏆 Pot awarded early to the last remaining player. Hand cleanup initiated."
    )


def action_award_pot_showdown():
    """Action for SHOWDOWN -> HAND_END."""
    print("ACTION: 🏆 Pot awarded based on showdown results. Hand cleanup initiated.")


def action_start_next_hand():
    """Action for HAND_END -> HAND_START."""
    print("ACTION: ✅ System Ready. Rotating dealer button and starting new HAND.")
    # In a real system, this would trigger the FSM reset or loop.


# Define the type for a transition entry: (NextState, ActionFunction)
TransitionEntry = Tuple[PokerState, Callable[[], None]]


class PokerFSM:
    def __init__(self):
        self.current_state = PokerState.HAND_START
        self.transition_table: Dict[PokerState, Dict[PokerEvent, TransitionEntry]] = (
            self._build_transition_table()
        )
        print(f"FSM Initialized. Current State: {self.current_state.name}")

    def _build_transition_table(
        self,
    ) -> Dict[PokerState, Dict[PokerEvent, TransitionEntry]]:
        """
        The central, rigid structure defining all FSM logic.
        Maps: CurrentState -> Event -> (NextState, ActionFunction)
        """

        # Helper to define betting round transitions, illustrating the power of the rigid structure
        def get_betting_transitions(
            next_deal_state: PokerState, next_state_continue: PokerState
        ):
            return {
                PokerEvent.BETTING_COMPLETE_CONTINUE: (
                    next_deal_state,
                    next_state_continue,
                ),
                PokerEvent.BETTING_COMPLETE_ABORT: (
                    PokerState.HAND_ABORTED,
                    action_award_pot_early,
                ),
            }

        return {
            # 1. Initialization
            PokerState.HAND_START: {
                PokerEvent.START_HAND: (
                    PokerState.PRE_FLOP_DEALING,
                    action_post_blinds_and_deal_private,
                ),
            },
            # 2. Pre-Flop Phase
            PokerState.PRE_FLOP_DEALING: {
                PokerEvent.DEALING_DONE: (
                    PokerState.PRE_FLOP_BETTING,
                    lambda: action_start_betting_round("Pre-Flop"),
                ),
            },
            PokerState.PRE_FLOP_BETTING: get_betting_transitions(
                PokerState.FLOP_DEALING, action_deal_flop
            ),
            # 3. Flop Phase
            PokerState.FLOP_DEALING: {
                PokerEvent.DEALING_DONE: (
                    PokerState.FLOP_DEAL_COMPLETE,
                    lambda: print("ACTION: Flop cards confirmed."),
                ),
            },
            PokerState.FLOP_DEAL_COMPLETE: {
                PokerEvent.BETTING_COMPLETE_CONTINUE: (
                    PokerState.FLOP_BETTING,
                    lambda: action_start_betting_round("Flop"),
                ),  # Start betting immediately
            },
            PokerState.FLOP_BETTING: get_betting_transitions(
                PokerState.TURN_DEALING, action_deal_turn
            ),
            # 4. Turn Phase
            PokerState.TURN_DEALING: {
                PokerEvent.DEALING_DONE: (
                    PokerState.TURN_DEAL_COMPLETE,
                    lambda: print("ACTION: Turn card confirmed."),
                ),
            },
            PokerState.TURN_DEAL_COMPLETE: {
                PokerEvent.BETTING_COMPLETE_CONTINUE: (
                    PokerState.TURN_BETTING,
                    lambda: action_start_betting_round("Turn"),
                ),  # Start betting immediately
            },
            PokerState.TURN_BETTING: get_betting_transitions(
                PokerState.RIVER_DEALING, action_deal_river
            ),
            # 5. River Phase
            PokerState.RIVER_DEALING: {
                PokerEvent.DEALING_DONE: (
                    PokerState.RIVER_DEAL_COMPLETE,
                    lambda: print("ACTION: River card confirmed."),
                ),
            },
            PokerState.RIVER_DEAL_COMPLETE: {
                PokerEvent.BETTING_COMPLETE_CONTINUE: (
                    PokerState.RIVER_BETTING,
                    lambda: action_start_betting_round("River"),
                ),  # Start betting immediately
            },
            PokerState.RIVER_BETTING: {
                # Final betting round leads to Showdown (no more dealing)
                PokerEvent.BETTING_COMPLETE_CONTINUE: (
                    PokerState.SHOWDOWN,
                    action_transition_to_showdown,
                ),
                PokerEvent.BETTING_COMPLETE_ABORT: (
                    PokerState.HAND_ABORTED,
                    action_award_pot_early,
                ),
            },
            # 6. Conclusion
            PokerState.SHOWDOWN: {
                PokerEvent.TRANSITION_TO_NEXT_HAND: (
                    PokerState.HAND_END,
                    action_award_pot_showdown,
                ),
            },
            PokerState.HAND_ABORTED: {
                PokerEvent.TRANSITION_TO_NEXT_HAND: (
                    PokerState.HAND_END,
                    lambda: print("ACTION: Cleanup complete."),
                ),
            },
            PokerState.HAND_END: {
                PokerEvent.START_HAND: (
                    PokerState.HAND_START,
                    action_start_next_hand,
                ),  # Loop back to the start
            },
        }

    def transition(self, event: PokerEvent):
        """Processes an input event using the rigid transition table."""

        print(f"\n--- Current State: {self.current_state.name} ---")
        print(f"--- Event Received: {event.name} ---")

        # Get the transition rule based on the current state and event
        transition_rule = self.transition_table.get(self.current_state, {}).get(event)

        if transition_rule:
            next_state, action_func = transition_rule

            # 1. Execute the action associated with the transition
            action_func()

            # 2. Transition to the next state
            self.current_state = next_state
            print(f"New State: {self.current_state.name}")
        else:
            print(
                f"⛔ ERROR: Invalid transition from {self.current_state.name} on event {event.name}. State unchanged."
            )


# --- Simulation Run ---

if __name__ == "__main__":
    game_fsm = PokerFSM()

    print("\n\n*** 1. Simulation of a Hand that Goes to SHOWDOWN ***")

    # Start Hand
    game_fsm.transition(PokerEvent.START_HAND)
    # Dealing Pre-Flop
    game_fsm.transition(PokerEvent.DEALING_DONE)
    # Pre-Flop Betting completes (multiple players remain)
    game_fsm.transition(PokerEvent.BETTING_COMPLETE_CONTINUE)

    # Flop Dealing
    game_fsm.transition(PokerEvent.DEALING_DONE)
    game_fsm.transition(PokerEvent.BETTING_COMPLETE_CONTINUE)  # Start Flop Betting
    # Flop Betting completes (multiple players remain)
    game_fsm.transition(PokerEvent.BETTING_COMPLETE_CONTINUE)

    # Turn Dealing
    game_fsm.transition(PokerEvent.DEALING_DONE)
    game_fsm.transition(PokerEvent.BETTING_COMPLETE_CONTINUE)  # Start Turn Betting
    # Turn Betting completes (multiple players remain)
    game_fsm.transition(PokerEvent.BETTING_COMPLETE_CONTINUE)

    # River Dealing
    game_fsm.transition(PokerEvent.DEALING_DONE)
    game_fsm.transition(PokerEvent.BETTING_COMPLETE_CONTINUE)  # Start River Betting
    # River Betting completes (multiple players remain) -> SHOWDOWN
    game_fsm.transition(PokerEvent.BETTING_COMPLETE_CONTINUE)

    # Showdown (cleanup/pot award triggered by a human/system input)
    game_fsm.transition(PokerEvent.TRANSITION_TO_NEXT_HAND)

    # Ready for next hand
    game_fsm.transition(PokerEvent.START_HAND)

    print("\n\n*** 2. Simulation of a Hand that is ABORTED Early (Walk) ***")

    # Start the new hand (FSM is currently in HAND_START)
    game_fsm.transition(PokerEvent.START_HAND)
    game_fsm.transition(PokerEvent.DEALING_DONE)

    # Pre-Flop Betting starts... and then ends with only one player remaining
    game_fsm.transition(PokerEvent.BETTING_COMPLETE_ABORT)

    # Cleanup/pot award triggered by a human/system input
    game_fsm.transition(PokerEvent.TRANSITION_TO_NEXT_HAND)

    # The FSM is now fully reset and ready for the next hand.

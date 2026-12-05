Feature: The canonical worked trace
  Tower A sends a Tier-0 fire alert to tower B with epoch salt 2. Wind, a swapped pair,
  a lost ACK and a timeout each happen once.

  Background:
    Given tower B expects authentication symbol 1 and epoch salt 2
    And tower A sends the alert with data 0 1 0 1

  Scenario: The alert becomes six symbols on the hearths
    Then the wire frame is 0 1 0 1 2 3
    And the hearths spell S0 S1 S0 S1 S2 S3

  Scenario: Wind flips symbol 4 and tower B asks again
    When tower B receives 0 1 0 2 2 3
    Then the syndrome is 1 4
    And tower B rejects the frame as PARITY_FAIL
    And tower B answers NACK
    And tower B does not relay it

  Scenario: Swapping symbols 1 and 4 is rejected
    When tower B receives 1 1 0 0 2 3
    Then the syndrome is 0 2
    And tower B rejects the frame as PARITY_FAIL
    And tower B answers NACK

  Scenario: The clean retry is accepted, relayed and acknowledged
    When tower B receives 0 1 0 1 2 3
    Then the syndrome is 0 0
    And tower B accepts it as new with sequence 0
    And tower B relays it to tower C
    And tower B answers ACK

  Scenario: A timeout duplicate is acknowledged again but not relayed twice
    Given tower B has already accepted 0 1 0 1 2 3
    When tower B receives 0 1 0 1 2 3
    Then tower B reports a duplicate
    And tower B answers ACK
    And tower C has received 1 unique packet

  Scenario: The whole trace in order
    When tower B receives these frames in turn
      | frame       |
      | 0 1 0 2 2 3 |
      | 1 1 0 0 2 3 |
      | 0 1 0 1 2 3 |
      | 0 1 0 1 2 3 |
    Then the answers in turn are NACK, NACK, ACK, ACK
    And tower C has received 1 unique packet

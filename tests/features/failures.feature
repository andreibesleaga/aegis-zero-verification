Feature: Failures at the receiver and at the sender

  Scenario: A frame with the wrong authentication symbol is quarantined
    Given tower B expects authentication symbol 1 and epoch salt 2
    When tower B receives a valid frame with data 0 3 0 1
    Then tower B reports AUTH_FAIL
    And tower B sends no answer
    And tower B does not relay it
    And tower B quarantines the frame

  Scenario: A heartbeat is acknowledged and never relayed
    Given tower B expects authentication symbol 1 and epoch salt 2
    When tower B receives a valid frame with data 4 1 0 0
    Then tower B reports a heartbeat
    And tower B answers ACK
    And tower B does not relay it

  Scenario: Three NACKs in a row step the sender down one mode
    Given tower A is in mode 1
    When tower A gets the answers NACK NACK NACK
    Then tower A is in mode 2

  Scenario: A timeout counts as a failure
    Given tower A is in mode 1
    When tower A gets the answers NACK TIMEOUT NACK
    Then tower A is in mode 2

  Scenario: Nine failures reach mode 3 and stay there
    Given tower A is in mode 1
    When tower A gets 12 NACK answers
    Then tower A is in mode 3

  Scenario: The sequence bit flips only on ACK
    Given tower A is in mode 1
    When tower A gets the answers NACK
    Then tower A still uses sequence 0
    When tower A gets the answers ACK
    Then tower A uses sequence 1

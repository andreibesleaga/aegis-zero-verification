Feature: Known limits of the protocol

  Scenario: One frame is slow and carries few bits
    Then one frame carries 9.29 bits
    And a frame needs 5.25 minutes per hop in mode 1

  Scenario: Latency over 720 km
    When the alert crosses 720 km with hops of 14 km
    Then it passes 51 hops
    And it needs at least 4.5 hours in mode 1
    And it needs at least 16.7 hours in mode 2

  Scenario: Heartbeat load
    Then an hourly heartbeat uses 9 percent of the hour in mode 1
    And an hourly heartbeat uses 32 percent of the hour in mode 2
    And an hourly heartbeat uses 95 percent of the hour in mode 3

  Scenario: Solar noon differs between towers
    Then solar noon differs by about 43 seconds between towers 14 km apart east to west at 45 degrees north

  Scenario: Authentication tags
    Then a tag of 2 symbols is forged with probability 1/25
    And a tag of 3 symbols is forged with probability 1/125
    And a tag of 4 symbols is forged with probability 1/625

  Scenario: Larger RSA keys do not stop Shor's algorithm
    Then factoring a 10240-bit modulus classically costs about 2^228.4 operations
    And Shor's qubit need grows 5 times and its gate count 125 times

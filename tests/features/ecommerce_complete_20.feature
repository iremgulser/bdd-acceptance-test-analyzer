Feature: E-Commerce Full Flow

  # ── LOGIN ────────────────────────────────────────────────────────────────

  Scenario: login01 - Successful login
    Given the login page is displayed
    When I enter username
    And I enter password
    And I click login button
    Then home page is displayed #atHome

  # ── LOGOUT ───────────────────────────────────────────────────────────────

  Scenario: logout01 - Logout
    Given I am on home page #atHome
    When I click logout button
    Then login page is displayed

  # ── SEARCH ───────────────────────────────────────────────────────────────

  Scenario: search01 - Search with single keyword
    Given I am on home page #atHome
    When I enter single keyword
    And I click search button
    Then product list page is displayed #productList

  Scenario: search02 - Search with multiple keywords
    Given I am on home page #atHome
    When I enter multiple keyword
    And I click search button
    Then product list page is displayed #productList

  # ── BROWSE ───────────────────────────────────────────────────────────────

  Scenario: browse01 - Select product list page
    Given I am on home page #atHome
    When I select a product list page
    Then product list page is displayed #productList

  Scenario: browse02 - Filter product list
    Given I am on product list page #productList
    When I select a filter
    And I click filter button
    Then filtered product list page is displayed #filteredList

  Scenario: browse03 - View product details from list
    Given I am on product list page #productList
    When I click on a product
    Then product details are displayed #productPage

  Scenario: browse04 - View product details from filtered list
    Given I am on filtered product list page #filteredList
    When I click on a product
    Then product details are displayed #productPage

  # ── CART ─────────────────────────────────────────────────────────────────

  Scenario: cart01 - Add product to cart
    Given I am on a product detail page #productPage
    When I select the amount
    And I click the add to cart button
    Then shopping cart page is displayed #shoppingCart

  # ── CHECKOUT ─────────────────────────────────────────────────────────────

  Scenario: check01 - Successful checkout with new address and new payment
    Given I have added an item to my shopping bag #shoppingCart
    When I click check out button
    And I enter new address
    And I enter new valid payment
    And I confirm valid order
    Then order taken is displayed #orderConfirmed

  Scenario: check02 - Successful checkout with existing address and existing payment
    Given I have added an item to my shopping bag #shoppingCart
    When I click check out button
    And I select existing address
    And I select existing payment
    And I confirm valid order
    Then order taken is displayed #orderConfirmed

  Scenario: check03 - Failed checkout with invalid payment
    Given I have added an item to my shopping bag #shoppingCart
    When I click check out button
    And I enter new address
    And I enter new invalid payment
    And I confirm invalid order
    Then invalid payment is displayed #checkoutPage

  # ── ACCOUNT ──────────────────────────────────────────────────────────────

  Scenario: acc01 - Update payment info
    Given I am on home page #atHome
    When I click account button
    And I update payment
    Then payment updated is displayed #accountPage

  Scenario: acc02 - Update address
    Given I am on home page #atHome
    When I click account button
    And I update address
    Then address updated is displayed #accountPage

  # ── ORDERS ───────────────────────────────────────────────────────────────

  Scenario: acc03 - Check orders
    Given I am on home page #atHome
    When I go to order list page
    And I click on an order
    Then order details are displayed #orderDetail

  # ── MISSING BDATs — AI tarafından tamamlandı ─────────────────────────────

  Scenario: acc04 - Go back home from account page
    Given I am on account page #accountPage
    When I click home icon
    Then home page is displayed #atHome

  Scenario: acc10 - Back to order list from order detail
    Given I am on order detail page #orderDetail
    When I press OK button
    Then order list page is displayed #orderList

  Scenario: order01 - View orders from order list
    Given I am on order list page #orderList
    When I click on an order
    Then order details are displayed #orderDetail

  Scenario: check04 - Cancel checkout
    Given I am on checkout page #checkoutPage
    When I click cancel button
    Then home page is displayed #atHome

  Scenario: order03 - Go to order list after confirmation
    Given order is confirmed #orderConfirmed
    When I press OK button
    Then order list page is displayed #orderList

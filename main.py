from postgres_driver import PostgresDriver


def main():
    # Example usage of PostgresDriver
    with PostgresDriver() as db:
        db.create_tables()

        # Add users and keep their IDs
        ivan_id = db.add_user("Иван", 25)
        maria_id = db.add_user("Мария", 30)
        alex_id = db.add_user("Алексей", 22)

        # Add some orders
        db.add_order(ivan_id, 1500.50)
        db.add_order(maria_id, 3200.00)

        # Fetch totals
        result = db.get_user_totals()

    print("\nСумма заказов по пользователям:\n")
    for row in result:
        print(
            f"ID={row[0]}, Имя={row[1]}, Сумма заказов={row[2]}"
        )


if __name__ == "__main__":
    main()
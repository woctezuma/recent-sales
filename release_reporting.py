def display_ranking(revenue_D, delta_in_days, num_ranks_to_show=15):
    rankings = (
        (
            "Most sold units",
            sorted(
                revenue_D.keys(),
                key=lambda x: revenue_D[x][0],
                reverse=True,
            ),
        ),
        (
            "Most profitable games",
            sorted(
                revenue_D.keys(),
                key=lambda x: revenue_D[x][1],
                reverse=True,
            ),
        ),
    )

    for title, ranking in rankings:
        print(
            "\n" + title
            + " over the first "
            + str(delta_in_days)
            + " days following their release:",
        )
        for i in range(min(num_ranks_to_show, len(ranking))):
            app_id = ranking[i]
            try:
                print(
                    f"{i + 1:02}"
                    + ".\tappID: "
                    + app_id
                    + "\tsold units: "
                    + f"{revenue_D[app_id][0]:7}"
                    + "\trevenue: "
                    + f"{int(revenue_D[app_id][1] / 100 / 1000):5}"
                    + "k€\t"
                    + revenue_D[app_id][-1],
                )
            except KeyError:
                print("Missing data for " + app_id)

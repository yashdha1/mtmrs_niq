def show_man_cmds() : 
    return """
    ############################ ALL THE AVAILABLE OPERATIONS ############################

    clear : Clear the terminal screen.
    logout: logout of the session.

    --man                                        : get the list of all the commands. 
    --list                                       : get all the media items available. 
    --review <media_id> <rating> <description>   : review a media item.
    --bulk-review <.csv file data>               : bulk review media items.
    --bulk-review-t <.csv file data> <workers>   : bulk review media items. with number of worker threads.
    --search <media_name_title>                  : check if certain media item is available or not. 
    --my-reviews                                 : List all of your reviews. 
    --top-rated <type> <genre>                   : Get the top rated media items: type, genre.
    --fav-a <media_id>                           : Add a media item to your favorites.
    --fav-g                                      : Get your favorite media items.
    --recommend <type>                           : Get the statistically top recommended media item for you.
    --notify                                     : Get notified for updates on media items you have intrest in.[Notificatios will be deleted once viewed]
"""
def show_man_cmds() : 
    return """
    ############################ ALL THE AVAILABLE OPERATIONS ############################

    clear : Clear the terminal screen.
    logout: logout of the session.

    --man                                        : get the list of all the commands. 
    --list                                       : get all the media items available. 
    --review <media_id> <rating> <description>   : review a media item.
    --bulk-review <.csv file data>               : bulk review media items.
    --search                                     : check if certain media item is available or not. 
    --my-reviews                                 : List all of your reviews. 
    --top-rated ""/<genre>                       : Get the top rated media items for a genre or overall.
    --recommend                                  : Get the statistically top recommended media item for you. 
    --notify <media_id>                          : Add the media item to your watchlist.
    --notify                                     : Get notified for updates on media items you have intrest in.         
"""
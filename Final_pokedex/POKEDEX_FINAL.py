#WRITE "streamlit run POKEDEX_TRIAL.py" in the terminal to run the code

import requests
import psycopg2
import streamlit as st

con = psycopg2.connect(
    host="postgresql://postgres.qgmcoqnftpjpbgkbvhib:[YOUR-PASSWORD]@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres",
    port=6543,
    dbname="postgres",
    user="postgres",
    password="ayushkumar2008"   # <-- rotate your password and paste the new one here, or better, use st.secrets
)
cur = con.cursor()

col1, col2, col3 = st.columns([1,2,1])

with col2:
    st.image("Assets/Pokelogo.png")



def poke_info():
        col1,col2,col3=st.columns([1,2,1])
        with col2:
            pokemon_user=st.text_input("enter pokemon you want details of",width=300)

        url= f"https://pokeapi.co/api/v2/pokemon/{pokemon_user}"
        if st.button("Search"):
                response= requests.get(url)
                if response.status_code==200:
                        poke_data=response.json()
                        st.info(f"Name: {poke_data['name']}")
                        st.info(f"Type: {poke_data['types'][0]['type']['name']}")
                        st.image(poke_data["sprites"]["front_default"],width=250)

                else:
                        st.error("invalid pokemon")



#understand ts
def create_team():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        team_name = st.text_input("Enter team name")

    pokemon_inputs = []
    for i in range(6):
        poke = st.text_input(f"Pokemon {i+1}", key=f"poke_{i}")
        pokemon_inputs.append(poke)

    if st.button("Save Team"):
        if not team_name:
            st.error("Please enter a team name.")
            return

        # lowercase the team name so it matches how Postgres stores
        # unquoted identifiers when we query it back later
        team_name = team_name.lower().strip()

        # 1. Validate and collect data
        team_data = []
        for i, poke_name in enumerate(pokemon_inputs):
            if not poke_name: continue

            # Fetch from API using the name provided
            url = f"https://pokeapi.co/api/v2/pokemon/{poke_name.lower().strip()}"
            response = requests.get(url)

            if response.status_code == 200:
                poke_data = response.json()
                p_name = poke_data["name"]
                p_type = poke_data["types"][0]["type"]["name"]
                team_data.append((i + 1, p_name, p_type))
            else:
                st.error(f"Invalid Pokémon: {poke_name}")
                return

        # 2. Save to database
        # Postgres uses double quotes for identifiers, not backticks
        cur.execute(f'DROP TABLE IF EXISTS "{team_name}"')
        cur.execute(f'CREATE TABLE "{team_name}" (id INT, name TEXT, type TEXT)')

        # Insert data
        insert_query = f'INSERT INTO "{team_name}" (id, name, type) VALUES (%s, %s, %s)'
        for entry in team_data:
            cur.execute(insert_query, entry)

        con.commit()
        st.success(f"Team '{team_name}' saved successfully!")

def view_teams():
    col1,col2,col3=st.columns([1,2,1])
    with col2:
        user_team = st.text_input("Enter the name of your team you want to view").lower().strip()

    if st.button("View Team"):
        cur.execute(f'SELECT * FROM "{user_team}"')

        result = cur.fetchall()

        for i in result:
            pokemon_name = i[1]

            url = f"https://pokeapi.co/api/v2/pokemon/{pokemon_name}"
            response = requests.get(url)

            if response.status_code == 200:
                poke_data = response.json()

                with st.expander(f"{i[1]}".capitalize()):
                    st.image(poke_data["sprites"]["front_default"],width=200)
                    st.info(f"Name: {i[1]}")
                    st.info(f"Type: {i[2]}")




def replace_poke():
    col1,col2,col3=st.columns([1,2,1])
    with col2:
        replace_team = st.text_input("Enter team name").lower().strip()
        old_poke = st.text_input("Enter name of Pokémon to REMOVE")
        new_poke = st.text_input("Enter name of Pokémon to ADD")

    if st.button("Apply Changes"):
        # 1. Fetch data for the new Pokemon
        url = f"https://pokeapi.co/api/v2/pokemon/{new_poke.lower().strip()}"
        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()
            new_name = data["name"]
            new_type = data["types"][0]["type"]["name"]

            # 2. Update the database table
            # We use %s to prevent SQL Injection on the VALUES
            sql = f'UPDATE "{replace_team}" SET name = %s, type = %s WHERE name = %s'
            val = (new_name, new_type, old_poke.lower().strip())


            cur.execute(sql, val)
            con.commit()
            if cur.rowcount > 0:
                st.success(f"Successfully replaced {old_poke} with {new_name}!")
            else:
                st.warning("Pokémon not found in your team.")
        else:
            st.error("Invalid new Pokémon name.")


user_inp=choice = choice = st.selectbox(
"Choose an option",
[
        "View info of any pokemon",
        "Create your own pokemon team",
        "View all saved teams",
        "Replace pokemon from an existing team"])



if user_inp=="View info of any pokemon":
    poke_info()

if user_inp=="Create your own pokemon team":
    create_team()

if user_inp=="View all saved teams":
    view_teams()

if user_inp=="Replace pokemon from an existing team":
    replace_poke()
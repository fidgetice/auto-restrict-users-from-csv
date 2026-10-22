import csv

file_in_path = 'followerlist_filtered_lenovolegion__2026-03-05_16-02-33.csv'

file_out_path = 'restrict_list.txt'

print("starting restrict text file generation")

with open(file_in_path, newline='') as csvfile:
    print("csv file opened for read\n")
    file_reader = csv.reader(csvfile, delimiter=',', dialect='excel')
    with open(file_out_path, "w") as file_out:
        print("text file opened for write\n")
        for row in file_reader:
            if row[0] != "userName":
                file_out.write(f"/restrict {row[0]}\n")
                print(f"restricted {row[0]}\n")

print("restrict text file generation successful")
    

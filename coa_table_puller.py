#Author: Jacob Pawlak
#File: coa_table_puller.py
#Date: 5/21/2026
#goooo blue team!

###### IMPORTS ######

import pymupdf
import os
import pandas

###### GLOBAlS ######

brands = {}
coa_path_list = []

###### MAIN ######

#open all of the documents in the "Brands folder/subfolder(s)"
for brand in os.listdir("./Brands"):
    #fill the brands dictionary and coa_path_list list by searching all "Brand" subdirectories
    brands_list = []
    for coa_doc in os.listdir("./Brands/{}".format(brand)):
        brands_list.append("./Brands/{}/{}".format(brand,coa_doc))
    brands[brand] = brands_list
    coa_path_list += brands_list

#print(brands)
#print(coa_path_list)

#for every coa doc in the coa_path_list, find the rectangular boundaries around the analytes table
for coa_doc in coa_path_list:
    print("Doc: {}".format(coa_doc))
    pdf_doc = pymupdf.open(coa_doc)[0]
    #use pymupdf.Page.search_for() to find "Analyte" (the first column name of the table)
    analyte_loc = pdf_doc.search_for("Analyte")
    if not analyte_loc:
        print("ANALYTE TEST NOT FOUND")
        continue
    else:
        analyte_loc = analyte_loc[0]

    #print("ANALYTE LOC:", analyte_loc)

    #grab the top y value for the rectangle around "Analayte"
    analyte_loc_y = int(analyte_loc.y0)

    #print("ANALYTE LOC Y VALUE:", analyte_loc_y)
    
    #there is slight variance in the table format - the bottom line can either be "Sum of Cannabinoids", or "Total"
    # we are going to look for the "Sum" line first - if we dont find it (empty list returned) we can begin looking for the "Total"
    sum_total_loc = pdf_doc.search_for("Sum of Cannabinoids")
    if not sum_total_loc:
        #there will be many "Total"s found in each document, so we need to narrow down to the one we want
        sum_total_loc = pdf_doc.search_for("Total")
        
        #total_thc_loc = pdf_doc.search_for("Total THC")
        #total_thc_loc = [loc for loc in total_thc_loc if loc.y0 >= analyte_loc_y]
        #print("TOTAL THC LOC:", total_thc_loc)
        #total_cbd_loc = pdf_doc.search_for("Total CBD")
        #total_cbd_loc = [loc for loc in total_cbd_loc if loc.y0 >= analyte_loc_y]
        #print("TOTAL CBD LOC:", total_cbd_loc)
        
        #we know that there is some boilerplate text under the Analytes table, so we are going to use that to help us find our lower bound.
        thc_formula_loc = pdf_doc.search_for("Total THC = ∆9-THCa * 0.877 + ∆9-THC")
        thc_formula_loc_y = int(thc_formula_loc[0].y0)
        
        #print("THC FORMULA LOC:", thc_formula_loc)

        #we know the upper bound will be the column header "Analytes", and our "Total" line wil not be lower than the THC Formula, so we are going to eliminate any Rects in the list
        # that are not in that range        
        sum_total_loc = [loc for loc in sum_total_loc if loc.y0 >= analyte_loc_y]
        sum_total_loc = [loc for loc in sum_total_loc if loc.y0 < thc_formula_loc_y]
    #once we have a smaller, constrained list, we know that the "Total" line we want will be the last one
    sum_total_loc = sum_total_loc[-1]
    
    #print("SUM/TOTAL LOC:", sum_total_loc)

    #we need to make a pymupdf.Rect rectangle to pass as a 'clip' for the table_finder function to make the text-search strategy easier
    table_clip = pymupdf.Rect(analyte_loc.x0, analyte_loc.y1, pdf_doc.rect.x1, sum_total_loc.y1)
    
    #print("TABLE CLIP RECT:", table_clip)
    
    #search the pdf_doc page for text tables inside the clip range
    analyte_tables = pdf_doc.find_tables(clip=table_clip, strategy="text")
    print("Found {} tables in {}".format(len(analyte_tables.tables), coa_doc))
    #expecting one table... will add functionality for split-pane tables like found in Accurate Test Labs's format
    for table in analyte_tables.tables:
        #make the text table a pandas dataframe for export
        print(table.to_pandas())
    print()